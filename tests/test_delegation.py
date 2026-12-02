from dataclasses import replace
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import unittest
from unittest.mock import patch
from uuid import uuid4

from scripts.delegation import Ledger, ROOT, codex_command, codex_process, find_codex, guard, main, run_process
from scripts.delegation_contract import Task


def task_for(task_id):
    return Task(task_id, "Inspect docs", ("docs/example.md",), "synthetic", "low", 30, 10,
                ("Summarize evidence",))


def worker(project, task_id):
    project = Path(project)

    def pause(task, *, timeout):
        (project / "ready").touch()
        while True:
            time.sleep(1)

    Ledger(project).run(task_for(task_id), pause)


class DelegationTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.project = Path(folder.name)
        self.ledger = Ledger(self.project)
        self.task = task_for(str(uuid4()))
        (self.project / "MODEL_POLICY.json").write_text(
            json.dumps({"codex_budget_per_phase": 50}), encoding="utf-8")
        transcript = self.project / "session.jsonl"
        transcript.write_text("{}", encoding="utf-8")
        self.event = {"session_id": "session", "transcript_path": str(transcript),
                      "tool_input": {"subagent_type": "researcher"}}

    def success(self, task, *, timeout):
        answer = json.dumps({"task_id": task.task_id, "summary": "Synthetic result",
                             "evidence": list(task.paths)})
        events = [
            {"type": "item.completed", "item": {"type": "agent_message", "text": answer}},
            {"type": "turn.completed", "usage": {"input_tokens": 15, "cached_input_tokens": 5,
                                                 "output_tokens": 7, "reasoning_tokens": 2}},
        ]
        return run_process([sys.executable, "-c", f"print({chr(10).join(map(json.dumps, events))!r})"],
                           "", timeout=timeout, cwd=self.project, env=None)

    def test_usage_persistence_duplicate_budget_and_phase(self):
        result = self.ledger.run(self.task, self.success)
        self.assertEqual("completed", result.status)
        self.assertEqual({"input_tokens": 15, "cached_input_tokens": 5,
                          "uncached_input_tokens": 10, "output_tokens": 7}, result.usage)
        reopened = Ledger(self.project)
        entries = guard.load_state(self.project)["codex_tasks"]
        self.assertEqual(22, entries[self.task.task_id]["charged"])
        self.assertEqual(result.usage, entries[self.task.task_id]["usage"])
        self.assertEqual("duplicate", reopened.run(self.task, None).status)
        other = replace(self.task, task_id=str(uuid4()))
        self.assertEqual("insufficient_budget", reopened.run(other, None).status)
        self.assertEqual(0, guard.budget_cli(["start-phase", "other", "--project", str(self.project)]))
        self.assertEqual("duplicate", reopened.run(self.task, None).status)
        self.assertEqual("completed", reopened.run(other, self.success).status)

    def test_claude_reservation_blocks_codex_without_charging_codex(self):
        self.assertEqual(0, guard.check_budget(self.event, self.project, {}))
        self.assertEqual("busy", self.ledger.run(self.task, None).status)
        self.assertEqual(0, guard.budget_cli(
            ["release-pending", "session", "researcher", "--project", str(self.project)]))
        self.assertEqual("completed", self.ledger.run(self.task, self.success).status)
        self.assertEqual(0, guard.phase_used(guard.load_state(self.project)))

    def test_concurrent_processes_and_crash_recovery(self):
        command = [sys.executable, "-c", "from tests.test_delegation import worker; "
                   "import sys; worker(*sys.argv[1:])", str(self.project), self.task.task_id]
        with subprocess.Popen(command, cwd=ROOT) as child:
            try:
                until = time.monotonic() + 15
                while not (self.project / "ready").exists():
                    if child.poll() is not None or time.monotonic() > until:
                        self.fail("synthetic launcher did not reserve the slot")
                    time.sleep(0.02)
                other = replace(self.task, task_id=str(uuid4()))
                self.assertEqual("busy", self.ledger.run(other, None).status)
                self.assertEqual("duplicate", self.ledger.run(self.task, None).status)
                self.assertEqual(2, guard.check_budget(self.event, self.project, {}))
                with self.assertRaisesRegex(ValueError, "still owns"):
                    self.ledger.recover(self.task.task_id, confirmed_stopped=True)
            finally:
                child.kill()
                child.wait(timeout=5)
        self.assertEqual("busy", self.ledger.run(other, None).status)
        self.assertEqual(2, guard.budget_cli(["start-phase", "other", "--project", str(self.project)]))
        self.assertEqual(0, main(["--project", str(self.project), "recover", self.task.task_id,
                                  "--confirm-stopped", "--usage", "10", "4", "5"]))
        self.assertEqual("duplicate", self.ledger.run(self.task, None).status)
        self.assertEqual("completed", self.ledger.run(other, self.success).status)

    def test_timeout_and_explicit_recovery(self):
        task = replace(self.task, timeout_seconds=1)

        def sleeper(task, *, timeout):
            return run_process([sys.executable, "-c", "import time; time.sleep(30)"],
                               "", timeout=timeout, cwd=self.project, env=None)

        self.assertEqual("timeout", self.ledger.run(task, sleeper).status)
        entry = guard.load_state(self.project)["codex_tasks"][task.task_id]
        self.assertEqual(30, entry["reserved"])
        with self.assertRaises(ValueError):
            self.ledger.recover(task.task_id, confirmed_stopped=False)
        self.assertEqual(0, main(["--project", str(self.project), "recover", task.task_id,
                                  "--confirm-stopped", "--charge-reservation"]))
        other = replace(task, task_id=str(uuid4()))
        self.assertEqual("insufficient_budget", self.ledger.run(other, None).status)

    def assert_tree_terminated(self, *, cancelled):
        marker = self.project / "survived"
        ready = self.project / "descendant-ready"
        descendant = (f"from pathlib import Path; import time; Path({str(ready)!r}).touch(); "
                      f"time.sleep(4); Path({str(marker)!r}).touch()")
        parent = ("import subprocess, sys, time; "
                  f"subprocess.Popen([sys.executable, '-c', {descendant!r}]); time.sleep(30)")
        command = [sys.executable, "-c", parent]
        original_wait = subprocess.Popen.wait

        def interrupt(child, timeout=None):
            if ready.exists() and timeout is not None and timeout <= 0.05:
                raise KeyboardInterrupt
            return original_wait(child, timeout)

        with patch.object(subprocess.Popen, "wait", interrupt if cancelled else original_wait):
            with self.assertRaises(KeyboardInterrupt if cancelled else subprocess.TimeoutExpired):
                run_process(command, "", timeout=2, cwd=self.project, env=None)
        self.assertTrue(ready.exists())
        time.sleep(4)
        self.assertFalse(marker.exists())

    def test_timeout_terminates_descendants(self):
        self.assert_tree_terminated(cancelled=False)

    def test_cancel_terminates_descendants(self):
        self.assert_tree_terminated(cancelled=True)

    def test_output_limit_and_corrupt_ledger(self):
        def flood(task, *, timeout):
            return run_process([sys.executable, "-c", "while True: print('x' * 4096)"],
                               "", timeout=timeout, cwd=self.project, env=None)

        with patch("scripts.delegation.MAX_OUTPUT_BYTES", 8192):
            self.assertEqual("output_limit", self.ledger.run(self.task, flood).status)
        path = Path(self.ledger.path)
        state = guard.load_state(self.project)
        self.assertEqual(30, state["codex_tasks"][self.task.task_id]["reserved"])
        state["codex_tasks"][self.task.task_id]["reserved"] = -1
        path.write_text(json.dumps(state), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "invalid Codex accounting"):
            self.ledger.reserve(replace(self.task, task_id=str(uuid4())))

    def test_model_cannot_be_parsed_as_a_flag(self):
        with self.assertRaisesRegex(ValueError, "invalid executor or model"):
            replace(self.task, model="--help")

    def test_codex_discovery_ignores_relative_and_project_path_entries(self):
        with TemporaryDirectory() as folder, \
                patch("scripts.delegation.os.get_exec_path", return_value=[".", str(self.project), folder]), \
                patch("scripts.delegation.shutil.which", return_value=True) as which:
            name = "codex.exe" if os.name == "nt" else "codex"
            expected = str((Path(folder) / name).resolve())
            self.assertEqual(expected, find_codex(self.project))
            which.assert_called_once_with(expected)

    def test_command_and_default_gate(self):
        command = codex_command("synthetic", ["--disable", "apps"], self.task)
        self.assertEqual(["--sandbox", "read-only", "--ephemeral", "--json", "--model", "synthetic", "-"],
                         command[command.index("--sandbox"):])
        self.assertIn('approval_policy="never"', command)
        self.assertIn("--ignore-user-config", command)
        self.assertIn("--ignore-rules", command)
        self.assertIn("sandbox_workspace_write.network_access=false", command)
        with patch.dict(os.environ, {"AGENT_HUB_CODEX_ENABLED": "1"}), \
                patch("scripts.delegation.find_codex") as which:
            self.assertEqual(2, main(["--project", str(self.project), "run", "missing.json"]))
            which.assert_not_called()
        self.assertFalse(Path(self.ledger.path).exists())

    def test_preflight_reuses_chatgpt_login_and_minimal_profile(self):
        with patch("scripts.delegation.REAL_LAUNCH_APPROVED", True), \
                patch("scripts.delegation.find_codex", return_value="synthetic"), \
                patch.dict(os.environ, {"OPENAI_API_KEY": "synthetic", "CODEX_HOME": "synthetic-home"}), \
                patch("scripts.delegation.codex_flags", return_value=["--disable", "apps"]) as profile, \
                patch("scripts.delegation.run_process") as process:
            process.side_effect = [(0, "codex-cli 0.171.0")]
            with self.assertRaisesRegex(ValueError, "unsupported Codex CLI version"):
                codex_process(self.project)
            process.side_effect = [(0, "codex-cli 0.172.0"), (0, "API key configured")]
            with self.assertRaisesRegex(ValueError, "existing ChatGPT login"):
                codex_process(self.project)
            profile.assert_not_called()
            process.side_effect = [(0, "codex-cli 0.172.0"), (0, "Logged in using ChatGPT\n"), (0, "")]
            invoke = codex_process(self.project)
            self.assertEqual(["synthetic", "login", "status"], process.call_args.args[0])
            env = process.call_args.kwargs["env"]
            self.assertTrue(process.call_args.kwargs["merge_stderr"])
            self.assertEqual("synthetic-home", env["CODEX_HOME"])
            self.assertNotIn("OPENAI_API_KEY", env)
            self.assertEqual(("synthetic", self.project, env, {}), profile.call_args.args)
            invoke(self.task, timeout=self.task.timeout_seconds)
            self.assertIn(self.task.task_id, process.call_args.args[1])
            self.assertEqual(self.task.timeout_seconds, process.call_args.kwargs["timeout"])
