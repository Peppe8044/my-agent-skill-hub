"""Offline Phase 11.1 contract and synthetic admission harness."""

from dataclasses import dataclass
import json
from pathlib import PurePosixPath
import re
from subprocess import TimeoutExpired
from threading import Lock
from uuid import UUID
import unicodedata


def is_text(value):
    return isinstance(value, str) and bool(value.strip())


def token_usage(input_tokens, cached_input_tokens, output_tokens):
    counts = (input_tokens, cached_input_tokens, output_tokens)
    if any(type(value) is not int or value < 0 for value in counts) or cached_input_tokens > input_tokens:
        raise ValueError("invalid usage")
    return {"input_tokens": input_tokens, "cached_input_tokens": cached_input_tokens,
            "uncached_input_tokens": input_tokens - cached_input_tokens, "output_tokens": output_tokens}


@dataclass(frozen=True)
class Task:
    task_id: str
    objective: str
    paths: tuple[str, ...]
    model: str
    effort: str
    token_budget: int
    timeout_seconds: int
    acceptance: tuple[str, ...]
    executor: str = "codex"

    def __post_init__(self):
        if str(UUID(self.task_id)) != self.task_id:
            raise ValueError("expected a canonical task UUID")
        if self.executor != "codex" or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", self.model):
            raise ValueError("invalid executor or model")
        if self.effort not in {"low", "medium", "high"}:
            raise ValueError("invalid effort")
        if any(type(value) is not int or value <= 0
               for value in (self.token_budget, self.timeout_seconds)):
            raise ValueError("budget and timeout must be positive integers")
        if not is_text(self.objective) or not isinstance(self.acceptance, tuple) or (
            not self.acceptance or not all(map(is_text, self.acceptance))
        ):
            raise ValueError("objective and acceptance criteria are required")
        if not isinstance(self.paths, tuple) or not self.paths:
            raise ValueError("at least one explicit relative path is required")
        for value in self.paths:
            if not is_text(value) or re.search(r'[:\\*?\x00-\x1f]', value):
                raise ValueError("invalid scope path")
            path = PurePosixPath(value)
            if path.is_absolute() or path.as_posix() != value or value == "." or ".." in path.parts:
                raise ValueError("invalid scope path")


@dataclass(frozen=True)
class Result:
    task_id: str
    status: str
    exit_code: int | None = None
    usage: dict | None = None
    summary: str | None = None
    evidence: tuple[str, ...] = ()


def read_result(task, returncode, jsonl):
    """Extract only terminal usage and the structured result from one turn."""
    if returncode:
        return Result(task.task_id, "process_error", returncode)
    usage = None
    answer = None
    try:
        for line in jsonl.splitlines():
            event = json.loads(line)
            if usage is not None:
                raise ValueError("event after terminal turn")
            if event["type"] in {"error", "turn.failed"}:
                return Result(task.task_id, "turn_error", returncode)
            if event["type"] == "item.completed" and event["item"]["type"] == "agent_message":
                answer = event["item"]["text"]
            if event["type"] == "turn.completed":
                raw = event["usage"]
                usage = token_usage(raw["input_tokens"], raw["cached_input_tokens"], raw["output_tokens"])
    except (AttributeError, ValueError, KeyError, TypeError, RecursionError):
        return Result(task.task_id, "incomplete", returncode)
    try:
        payload = json.loads(answer)
        evidence = payload["evidence"]
        if usage is None or payload["task_id"] != task.task_id or not is_text(payload["summary"]):
            raise ValueError("missing result")
        if not isinstance(evidence, list) or not evidence or any(
            path not in task.paths for path in evidence
        ):
            raise ValueError("missing or out-of-scope evidence")
    except (ValueError, KeyError, TypeError, RecursionError):
        return Result(task.task_id, "incomplete", returncode, usage)
    summary = "".join(" " if unicodedata.category(char).startswith("C") else char
                      for char in payload["summary"][:1000])
    return Result(task.task_id, "completed", returncode, usage, summary,
                  tuple(dict.fromkeys(evidence)))


class Simulation:
    """Single-slot test harness. The injected callback never defaults to a process."""

    def __init__(self, codex_token_cap):
        if type(codex_token_cap) is not int or codex_token_cap <= 0:
            raise ValueError("invalid synthetic Codex cap")
        self._remaining = codex_token_cap
        self._seen = set()
        self._slot = Lock()

    def run(self, task, simulated_process):
        if not self._slot.acquire(blocking=False):
            return Result(task.task_id, "busy")
        try:
            if task.task_id in self._seen:
                return Result(task.task_id, "duplicate")
            if task.token_budget > self._remaining:
                return Result(task.task_id, "insufficient_budget")
            self._seen.add(task.task_id)
            self._remaining -= task.token_budget
            try:
                returncode, stdout = simulated_process(task, timeout=task.timeout_seconds)
            except TimeoutExpired:
                return Result(task.task_id, "timeout")
            except OSError:
                return Result(task.task_id, "process_error")
            result = read_result(task, returncode, stdout)
            if result.usage is not None:
                used = result.usage["input_tokens"] + result.usage["output_tokens"]
                self._remaining += task.token_budget - used
            return result
        finally:
            self._slot.release()
