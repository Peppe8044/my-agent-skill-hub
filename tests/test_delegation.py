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

from scripts.delegation import Ledger, ROOT, codex_command, codex_process, guard, main, run_process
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

    def test_cancel_retains_reservation(self):
        with patch("scripts.delegation.subprocess.Popen") as popen:
            child = popen.return_value
            child.wait.side_effect = [KeyboardInterrupt, -1]

            def interrupted(task, *, timeout):
                return run_process(["synthetic"], "", timeout=timeout, cwd=self.project, env=None)

            self.assertEqual("cancelled", self.ledger.run(self.task, interrupted).status)
            child.kill.assert_called_once()
            self.assertEqual(30, guard.load_state(self.project)["codex_tasks"][self.task.task_id]["reserved"])

    def test_command_and_default_gate(self):
        command = codex_command("synthetic", ["--disable", "apps"], self.task)
        self.assertEqual(["--sandbox", "read-only", "--ephemeral", "--json", "--model", "synthetic", "-"],
                         command[command.index("exec") + 1:])
        self.assertIn("never", command)
        self.assertIn("sandbox_workspace_write.network_access=false", command)
        with patch.dict(os.environ, {"AGENT_HUB_CODEX_ENABLED": "1"}), \
                patch("scripts.delegation.shutil.which") as which:
            self.assertEqual(2, main(["--project", str(self.project), "run", "missing.json"]))
            which.assert_not_called()
        self.assertFalse(Path(self.ledger.path).exists())

    def test_preflight_reuses_chatgpt_login_and_minimal_profile(self):
        with patch("scripts.delegation.REAL_LAUNCH_APPROVED", True), \
                patch("scripts.delegation.shutil.which", return_value="synthetic"), \
                patch.dict(os.environ, {"OPENAI_API_KEY": "synthetic", "CODEX_HOME": "synthetic-home"}), \
                patch("scripts.delegation.subprocess.run") as preflight, \
                patch("scripts.delegation.codex_flags", return_value=["--disable", "apps"]) as profile, \
                patch("scripts.delegation.run_process", return_value=(0, "")) as process:
            preflight.return_value = subprocess.CompletedProcess([], 0, b"API key configured")
            with self.assertRaisesRegex(ValueError, "existing ChatGPT login"):
                codex_process(self.project)
            profile.assert_not_called()
            preflight.return_value = subprocess.CompletedProcess([], 0, b"Logged in using ChatGPT\n")
            invoke = codex_process(self.project)
            self.assertEqual(["synthetic", "login", "status"], preflight.call_args.args[0])
            env = preflight.call_args.kwargs["env"]
            self.assertEqual("synthetic-home", env["CODEX_HOME"])
            self.assertNotIn("OPENAI_API_KEY", env)
            profile.assert_called_once_with("synthetic", self.project, env, {})
            invoke(self.task, timeout=self.task.timeout_seconds)
            self.assertIn(self.task.task_id, process.call_args.args[1])
            self.assertEqual(self.task.timeout_seconds, process.call_args.kwargs["timeout"])
