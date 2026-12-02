"""Cooperative Codex admission using the same project ledger as Claude."""
import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import signal
from threading import Thread
import time
from uuid import UUID

if __package__:
    from .delegation_contract import Result, Task, read_result, token_usage
    from .mcp_profiles import codex_flags
else:
    from delegation_contract import Result, Task, read_result, token_usage
    from mcp_profiles import codex_flags

# These files are installed together, with the hooks at the project root.
ROOT = Path(__file__).resolve().parent.parent
if ROOT.name == ".agent-hub":
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / ".claude/hooks"))
import model_guard as guard
from token_usage import state_lock


# Activation requires a reviewed source change. No CLI, policy or env override.
REAL_LAUNCH_APPROVED = False
MAX_INPUT_BYTES = 64 * 1024
CODEX_VERSION = "codex-cli 0.172.0"
MAX_OUTPUT_BYTES = 2 * 1024 * 1024
RUNTIME_ENV = {
    "APPDATA", "CODEX_HOME", "HOME", "HOMEDRIVE", "HOMEPATH", "LOCALAPPDATA",
    "PATH", "SYSTEMROOT", "TEMP", "TMP", "TMPDIR", "USERPROFILE",
    "XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_RUNTIME_DIR",
}


class Ledger:
    def __init__(self, project):
        self.project = Path(project).resolve()
        self.path = str(self.project / guard.STATE_REL)

    def owner_lock(self, task_id):
        return state_lock(self.path + ".tasks/" + task_id, blocking=False)

    def reserve(self, task):
        with state_lock(self.path):
            state = guard.load_state(self.project)
            tasks = state.setdefault("codex_tasks", {})
            if task.task_id in tasks:
                return "duplicate"
            policy = guard.load_policy(self.project)
            guard.refresh(state, policy)
            if guard.executor_slots(state) >= min(guard.limit(policy, "default_parallel_agents"),
                                                   guard.limit(policy, "max_parallel_agents")):
                return "busy"
            phase = state["phase"]
            committed = sum(entry["reserved"] + entry["charged"] for entry in tasks.values()
                            if entry["phase"] == phase)
            if committed + task.token_budget > guard.limit(policy, "codex_budget_per_phase"):
                return "insufficient_budget"
            tasks[task.task_id] = {
                "phase": phase, "reserved": task.token_budget, "charged": 0, "status": "running",
                "usage": None,
            }
            guard.save_state(self.project, state)
            return None

    def settle(self, result, *, charge_reservation=False):
        with state_lock(self.path):
            state = guard.load_state(self.project)
            entry = state.get("codex_tasks", {}).get(result.task_id)
            if not entry or not entry["reserved"]:
                raise ValueError("no outstanding Codex reservation")
            if result.usage is not None:
                entry["charged"] = result.usage["input_tokens"] + result.usage["output_tokens"]
                entry["reserved"] = 0
            elif charge_reservation:
                entry["charged"] = entry["reserved"]
                entry["reserved"] = 0
            entry.update(status=result.status, usage=result.usage)
            guard.save_state(self.project, state)

    def recover(self, task_id, *, confirmed_stopped, usage=None):
        if str(UUID(task_id)) != task_id or not confirmed_stopped:
            raise ValueError("recovery requires a canonical UUID and confirmation of stopped processes")
        if usage is not None:
            usage = token_usage(usage["input_tokens"], usage["cached_input_tokens"],
                                usage["output_tokens"])
        with self.owner_lock(task_id) as acquired:
            if not acquired:
                raise ValueError("the launcher still owns this task")
            self.settle(Result(task_id, "recovered", usage=usage), charge_reservation=usage is None)

    def run(self, task, process):
        with self.owner_lock(task.task_id) as acquired:
            if not acquired:
                return Result(task.task_id, "duplicate")
            rejection = self.reserve(task)
            if rejection:
                return Result(task.task_id, rejection)
            try:
                returncode, stdout = process(task, timeout=task.timeout_seconds)
                result = read_result(task, returncode, stdout)
            except subprocess.TimeoutExpired:
                result = Result(task.task_id, "timeout")
            except KeyboardInterrupt:
                result = Result(task.task_id, "cancelled")
            except OutputLimitError:
                result = Result(task.task_id, "output_limit")
            except (OSError, UnicodeError):
                result = Result(task.task_id, "process_error")
            self.settle(result)
            return result


class OutputLimitError(OSError):
    pass


def windows_job():
    """Create a non-inheritable Job whose last handle closes the process tree."""
    import ctypes as c
    from ctypes import wintypes as w

    class Limits(c.Structure):
        _fields_ = [
            ("process_time", c.c_int64), ("job_time", c.c_int64), ("flags", w.DWORD),
            ("min_working_set", c.c_size_t), ("max_working_set", c.c_size_t),
            ("active_process_limit", w.DWORD), ("affinity", c.c_size_t),
            ("priority", w.DWORD), ("scheduling", w.DWORD),
        ]

    class ExtendedLimits(c.Structure):
        _fields_ = [("limits", Limits), ("io", c.c_uint64 * 6), ("memory", c.c_size_t * 4)]

    kernel = c.WinDLL("kernel32", use_last_error=True)
    kernel.CreateJobObjectW.argtypes = (c.c_void_p, w.LPCWSTR)
    kernel.CreateJobObjectW.restype = w.HANDLE
    kernel.SetInformationJobObject.argtypes = (w.HANDLE, c.c_int, c.c_void_p, w.DWORD)
    kernel.AssignProcessToJobObject.argtypes = (w.HANDLE, w.HANDLE)
    kernel.CloseHandle.argtypes = (w.HANDLE,)
    handle = kernel.CreateJobObjectW(None, None)
    if not handle:
        raise c.WinError(c.get_last_error())
    limits = ExtendedLimits()
    limits.limits.flags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    if not kernel.SetInformationJobObject(handle, 9, c.byref(limits), c.sizeof(limits)):
        error = c.WinError(c.get_last_error())
        kernel.CloseHandle(handle)
        raise error

    def attach(child):
        if not kernel.AssignProcessToJobObject(handle, int(child._handle)):
            raise c.WinError(c.get_last_error())

    return attach, lambda: kernel.CloseHandle(handle)


# The trusted bootstrap cannot start the target until Job assignment succeeds.
WINDOWS_BOOTSTRAP = (
    "import msvcrt, os, subprocess, sys; msvcrt.setmode(0, os.O_BINARY); "
    "sys.exit(subprocess.call(sys.argv[1:]) if os.read(0, 1) == b'1' else 1)"
)


def run_process(command, prompt, *, timeout, cwd, env, merge_stderr=False):
    request = prompt.encode("utf-8")
    if len(request) > MAX_INPUT_BYTES:
        raise ValueError("prompt exceeds byte limit")
    windows = os.name == "nt"
    attach, close_job = windows_job() if windows else (None, None)
    launch = [sys.executable, "-I", "-S", "-c", WINDOWS_BOOTSTRAP, *command] if windows else command
    child = None
    reader = writer = None
    output = []
    failures = []

    def capture():
        try:
            output.append(child.stdout.read(MAX_OUTPUT_BYTES + 1))
        except OSError as exc:
            failures.append(exc)

    def send():
        try:
            with child.stdin:
                child.stdin.write((b"1" if windows else b"") + request)
        except BrokenPipeError:
            pass
        except OSError as exc:
            failures.append(exc)

    deadline = time.monotonic() + timeout
    try:
        child = subprocess.Popen(launch, cwd=cwd, env=env, stdin=subprocess.PIPE,
                                 stdout=subprocess.PIPE, start_new_session=not windows,
                                 stderr=subprocess.STDOUT if merge_stderr else subprocess.DEVNULL)
        if attach:
            attach(child)
        reader = Thread(target=capture, daemon=True)
        writer = Thread(target=send, daemon=True)
        reader.start()
        writer.start()
        while True:
            if output and len(output[0]) > MAX_OUTPUT_BYTES:
                raise OutputLimitError("stdout exceeds byte limit")
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise subprocess.TimeoutExpired(command, timeout)
            try:
                child.wait(timeout=min(0.05, remaining))
                break
            except subprocess.TimeoutExpired:
                continue
    finally:
        if close_job:
            close_job()
        if child is not None:
            if windows:
                # Also covers failed assignment before the bootstrap was released.
                if child.poll() is None:
                    child.kill()
            else:
                try:
                    os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            child.wait(timeout=5)
            for worker, stream in ((reader, child.stdout), (writer, child.stdin)):
                if worker is not None and worker.ident is not None:
                    worker.join(timeout=1)
                    if worker.is_alive():
                        raise OSError("process pipe did not close")
                stream.close()
    if failures or not output:
        raise OSError("process I/O failed")
    if len(output[0]) > MAX_OUTPUT_BYTES:
        raise OutputLimitError("stdout exceeds byte limit")
    return child.returncode, output[0].decode("utf-8")


def codex_command(executable, flags, task):
    return [executable, *flags, "-c", 'approval_policy="never"',
            "-c", 'forced_login_method="chatgpt"',
            "-c", 'history.persistence="none"',
            "-c", "agents.enabled=false", "-c", 'model_provider="openai"',
            "-c", 'chatgpt_base_url="https://chatgpt.com/backend-api/"',
            "-c", 'web_search="disabled"', "-c", "sandbox_workspace_write.network_access=false",
            "-c", 'shell_environment_policy.inherit="none"',
            "--disable", "multi_agent", "--disable", "multi_agent_v2", "--disable", "hooks",
            "-c", f'model_reasoning_effort="{task.effort}"',
            "exec", "--ignore-user-config", "--ignore-rules", "--strict-config", "--sandbox", "read-only", "--ephemeral", "--json", "--model", task.model, "-"]


def find_codex(project):
    name = "codex.exe" if os.name == "nt" else "codex"
    for entry in os.get_exec_path():
        directory = Path(entry.strip('"'))
        if not directory.is_absolute():
            continue
        candidate = (directory / name).resolve()
        if not candidate.is_relative_to(project) and shutil.which(str(candidate)):
            return str(candidate)
    raise ValueError("native Codex executable not found on absolute PATH outside the project")


def codex_process(project):
    if not REAL_LAUNCH_APPROVED:
        raise ValueError("real Codex launch disabled pending security approval")
    executable = find_codex(project)

    env = {key: value for key, value in os.environ.items() if key.upper() in RUNTIME_ENV}
    def query(args, *, merge_stderr=False):
        code, output = run_process([executable, *args], "", timeout=20, cwd=project,
                                   env=env, merge_stderr=merge_stderr)
        if code:
            raise ValueError("Codex preflight failed")
        return output

    if query(["--version"]).strip() != CODEX_VERSION:
        raise ValueError("unsupported Codex CLI version")
    if "Logged in using ChatGPT" not in query(["login", "status"], merge_stderr=True).splitlines():
        raise ValueError("an existing ChatGPT login is required")
    flags = codex_flags(executable, project, env, {}, query=lambda args: query(args).encode("utf-8"))

    def process(task, *, timeout):
        prompt = ("Review only the listed paths. Return one JSON object with task_id, "
                  "summary and evidence (a list of paths from the task).\n"
                  + json.dumps(asdict(task), ensure_ascii=False))
        return run_process(codex_command(executable, flags, task), prompt,
                           timeout=timeout, cwd=project, env=env)

    return process


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run")
    run.add_argument("task", type=Path)
    recover = commands.add_parser("recover")
    recover.add_argument("task_id")
    recover.add_argument("--confirm-stopped", action="store_true", required=True)
    counts = recover.add_mutually_exclusive_group(required=True)
    counts.add_argument("--charge-reservation", action="store_true")
    counts.add_argument("--usage", nargs=3, type=int, metavar=("INPUT", "CACHED", "OUTPUT"))
    args = parser.parse_args(argv)
    ledger = Ledger(args.project)
    try:
        if args.command == "recover":
            usage = token_usage(*args.usage) if args.usage is not None else None
            ledger.recover(args.task_id, confirmed_stopped=args.confirm_stopped, usage=usage)
            print(json.dumps({"task_id": args.task_id, "status": "recovered"}))
            return 0
        process = codex_process(ledger.project)
        with args.task.open("rb") as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError("task exceeds byte limit")
        data = json.loads(raw.decode("utf-8"))
        for key in ("paths", "acceptance"):
            if not isinstance(data[key], list):
                raise ValueError("expected arrays for paths and acceptance")
            data[key] = tuple(data[key])
        result = ledger.run(Task(**data), process)
        record = asdict(result)
        record["untrusted_summary"] = record.pop("summary")
        print(json.dumps(record))
        return 0 if result.status == "completed" else 2
    except (ValueError, KeyError, TypeError, RecursionError, OSError, subprocess.TimeoutExpired) as exc:
        if args.command == "run" and not REAL_LAUNCH_APPROVED:
            print("real Codex launch disabled pending security approval", file=sys.stderr)
        else:
            print(f"delegation operation failed ({type(exc).__name__})", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
