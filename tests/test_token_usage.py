import importlib
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


HOOKS = Path(__file__).resolve().parents[1] / ".claude/hooks"
sys.path.insert(0, str(HOOKS))
try:
    guard = importlib.import_module("model_guard")
    tracker = importlib.import_module("usage_tracker")
finally:
    sys.path.pop(0)


def assistant(usage=None, **fields):
    return {"type": "assistant", "message": {"usage": usage, **fields}}


class TokenUsageTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.main = self.root / "session.jsonl"
        self.main.touch()
        subs = self.root / "session" / "subagents"
        subs.mkdir(parents=True)
        self.worker = subs / "agent-a.jsonl"

    def write(self, *records):
        lines = "".join(json.dumps(row) + "\n" for row in records)
        self.worker.write_text(lines + '{"incomplete":', encoding="utf-8")

    def test_both_hooks_use_latest_cumulative_snapshot(self):
        self.write(
            assistant({"input_tokens": 3, "output_tokens": 1}, id="m", model="fixture"),
            assistant({"output_tokens": 7,
                       "output_tokens_details": {"reasoning_tokens": 4}}, id="m"),
            assistant(id="m"),
        )
        record = {}
        self.assertTrue(guard.session_usage(str(self.main), record, guard.DEFAULT_WEIGHTS))
        usage = record["usage"]
        self.assertEqual(10, guard.weighted(usage, guard.DEFAULT_WEIGHTS))
        self.assertEqual(7, usage["output"])
        self.assertEqual(4, usage["reasoning_tokens"])
        tracker.track({"session_id": "s", "transcript_path": str(self.main)}, self.root)
        totals = tracker.summary(self.root)["by_model"]["fixture"]
        self.assertEqual((3, 7, 4, 1), tuple(totals[k] for k in
                         ("input_tokens", "output_tokens", "reasoning_tokens", "messages")))

    def test_historical_rows_without_ids_and_partial_updates(self):
        self.write(
            {"message": {"model": "fixture", "usage": {"output_tokens": 2}}},
            assistant({"output_tokens": 3}, model="fixture"),
            assistant(id="m", model="fixture"),
            assistant({"cache_read_input_tokens": 50, "output_tokens": 5}, id="m"),
            assistant({"cache_read_input_tokens": None, "output_tokens": 4}, id="m"),
        )
        counts = tracker.read_models(self.worker)["fixture"]
        self.assertEqual((9, 50, 3), tuple(counts[k] for k in
                         ("output_tokens", "cache_read_input_tokens", "messages")))
        self.assertNotIn("reasoning_tokens", counts)

    def test_concurrent_tracker_writes_same_session(self):
        self.write(assistant({"output_tokens": 7}, id="m", model="fixture"))
        payload = json.dumps({"session_id": "s", "transcript_path": str(self.main)})
        env = dict(os.environ, CLAUDE_PROJECT_DIR=str(self.root))
        processes = [subprocess.Popen([sys.executable, str(HOOKS / "usage_tracker.py")],
                                      stdin=subprocess.PIPE, stderr=subprocess.PIPE,
                                      text=True, env=env) for _ in range(4)]
        for process in processes:
            process.stdin.write(payload)
            process.stdin.close()
        for process in processes:
            self.assertEqual(0, process.wait(timeout=15))
            with process.stderr:
                self.assertEqual("", process.stderr.read())
        self.assertEqual(7, tracker.summary(self.root)["by_model"]["fixture"]["output_tokens"])

    def test_concurrent_guard_updates_keep_both_sessions(self):
        second = self.root / "other.jsonl"
        second.touch()
        events = [{"session_id": str(i), "transcript_path": str(path), "tool_input": {"subagent_type": "worker"}}
                  for i, path in enumerate((self.main, second))]
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual([0, 0], list(pool.map(
                lambda event: guard.check_budget(event, self.root, {"default_parallel_agents": 2}), events)))
        self.assertEqual({"0", "1"}, set(guard.load_state(self.root)["sessions"]))
