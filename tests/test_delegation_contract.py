import json
from dataclasses import replace
import subprocess
import unittest
from uuid import uuid4

from scripts.delegation_contract import Simulation, Task


class DelegationContractTests(unittest.TestCase):
    def setUp(self):
        self.task = Task(str(uuid4()), "Inspect docs", ("docs/example.md",),
                         "synthetic", "medium", 30, 10, ("Summarize evidence",))
        self.simulation = Simulation(50)

    def events(self, evidence=None):
        return [
            {"type": "item.completed", "item": {"type": "agent_message", "text": json.dumps({
                "task_id": self.task.task_id, "summary": "Synthetic result",
                "evidence": list(self.task.paths) if evidence is None else evidence,
            })}},
            {"type": "turn.completed", "usage": {
                "input_tokens": 15, "cached_input_tokens": 5, "output_tokens": 7,
            }},
        ]

    @staticmethod
    def jsonl(events):
        return "\n".join(map(json.dumps, events))

    def test_success_duplicate_and_budget(self):
        def process(task, timeout):
            self.assertEqual(task, self.task)
            self.assertEqual(timeout, 10)
            return 0, self.jsonl(self.events())

        result = self.simulation.run(self.task, process)
        self.assertEqual(result.status, "completed")
        self.assertEqual(result.evidence, self.task.paths)
        self.assertEqual(result.usage["cached_input_tokens"], 5)
        self.assertEqual(result.exit_code, 0)
        self.assertEqual(self.simulation.run(self.task, None).status, "duplicate")
        other = replace(self.task, task_id=str(uuid4()))
        self.assertEqual(self.simulation.run(other, None).status, "insufficient_budget")

    def test_timeout_and_recursive_admission(self):
        def process(task, timeout):
            other = replace(task, task_id=str(uuid4()))
            self.assertEqual(self.simulation.run(other, None).status, "busy")
            raise subprocess.TimeoutExpired("synthetic", timeout)

        self.assertEqual(self.simulation.run(self.task, process).status, "timeout")
        self.assertEqual(self.simulation.run(self.task, None).status, "duplicate")
        other = replace(self.task, task_id=str(uuid4()))
        self.assertEqual(self.simulation.run(other, None).status, "insufficient_budget")

    def test_process_failure_preserves_exit_code(self):
        result = self.simulation.run(self.task, lambda *args, **kwargs: (17, ""))
        self.assertEqual((result.status, result.exit_code), ("process_error", 17))

    def test_incomplete_and_failed_turns(self):
        for events, status in (
            (self.events()[:-1], "incomplete"),
            (self.events()[1:], "incomplete"),
            (self.events(["outside.md"]), "incomplete"),
            (self.events() + self.events()[1:], "incomplete"),
            ([{"type": "turn.failed"}], "turn_error"),
        ):
            with self.subTest(events=events):
                result = Simulation(50).run(
                    self.task, lambda *args, **kwargs: (0, self.jsonl(events)))
                self.assertEqual(result.status, status)

    def test_invalid_contract(self):
        for changes in ({"paths": ("../outside",)}, {"paths": ("a\\b",)},
                        {"effort": "max"}, {"executor": "opus"}, {"token_budget": True}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                replace(self.task, **changes)
