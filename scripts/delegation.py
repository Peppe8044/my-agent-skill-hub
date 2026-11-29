"""Cooperative Codex admission using the same project ledger as Claude."""
import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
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
            except OSError:
                result = Result(task.task_id, "process_error")
            self.settle(result)
            return result


def run_process(command, prompt, *, timeout, cwd, env):
    # Avoid pipe waits if the child stops reading or descendants retain stdout.
    with tempfile.TemporaryFile() as request, tempfile.TemporaryFile() as output:
        request.write(prompt.encode("utf-8"))
        request.seek(0)
        child = subprocess.Popen(command, cwd=cwd, env=env, stdin=request,
                                 stdout=output, stderr=subprocess.DEVNULL)
        try:
            child.wait(timeout=timeout)
        except (subprocess.TimeoutExpired, KeyboardInterrupt, OSError):
            child.kill()
            child.wait(timeout=5)
            raise
        output.seek(0)
        data = output.read(MAX_OUTPUT_BYTES + 1)
    if len(data) > MAX_OUTPUT_BYTES:
        return child.returncode, ""
    return child.returncode, data.decode("utf-8", errors="replace")


def codex_command(executable, flags, task):
    return [executable, *flags, "-a", "never", "-c", 'model_provider="openai"',
            "-c", 'chatgpt_base_url="https://chatgpt.com/backend-api/"',
            "-c", 'web_search="disabled"', "-c", "sandbox_workspace_write.network_access=false",
            "-c", 'shell_environment_policy.inherit="none"',
            "--disable", "multi_agent", "--disable", "multi_agent_v2", "--disable", "hooks",
            "-c", f'model_reasoning_effort="{task.effort}"',
            "exec", "--sandbox", "read-only", "--ephemeral", "--json", "--model", task.model, "-"]


def codex_process(project):
    if not REAL_LAUNCH_APPROVED:
        raise ValueError("real Codex launch disabled pending security approval")
    executable = shutil.which("codex.exe" if os.name == "nt" else "codex")
    if not executable:
        raise ValueError("native Codex executable not found")
    env = {key: value for key, value in os.environ.items() if key.upper() in RUNTIME_ENV}
    login = subprocess.run([executable, "login", "status"], cwd=project, env=env, timeout=20,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    if login.returncode or b"Logged in using ChatGPT" not in login.stdout.splitlines():
        raise ValueError("an existing ChatGPT login is required")
    flags = codex_flags(executable, project, env, {})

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
        data = json.loads(args.task.read_text(encoding="utf-8"))
        for key in ("paths", "acceptance"):
            if not isinstance(data[key], list):
                raise ValueError("expected arrays for paths and acceptance")
            data[key] = tuple(data[key])
        result = ledger.run(Task(**data), process)
        print(json.dumps(asdict(result)))
        return 0 if result.status == "completed" else 2
    except (ValueError, KeyError, TypeError, OSError, subprocess.TimeoutExpired) as exc:
        if args.command == "run" and not REAL_LAUNCH_APPROVED:
            print("real Codex launch disabled pending security approval", file=sys.stderr)
        else:
            print(f"delegation operation failed ({type(exc).__name__})", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
