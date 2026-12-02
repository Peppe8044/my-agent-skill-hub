"""Shared Claude transcript accounting and serialized JSON writes."""
from contextlib import contextmanager
import errno
import json
import os
import tempfile


FIELDS = ("input_tokens", "output_tokens", "cache_creation_input_tokens",
          "cache_read_input_tokens")
REASONING = "reasoning_tokens"


def _count(value):
    return type(value) is int and value >= 0


def read_models(path):
    """Merge cumulative assistant snapshots by ID. The latest reported field wins."""
    messages = {}
    with open(path, encoding="utf-8", errors="replace") as transcript:
        for index, line in enumerate(transcript):
            try:
                record = json.loads(line)
            except ValueError:
                continue
            if not isinstance(record, dict) or record.get("type") not in (None, "assistant"):
                continue
            message = record.get("message")
            if not isinstance(message, dict):
                continue
            usage = message.get("usage")
            model = message.get("model")
            message_id = message.get("id")
            key = message_id if isinstance(message_id, str) and message_id else index
            snapshot = messages.setdefault(key, {"model": "unknown"})
            if isinstance(model, str) and model:
                snapshot["model"] = model
            if not isinstance(usage, dict):
                continue
            for field in FIELDS:
                if _count(usage.get(field)):
                    snapshot[field] = usage[field]
            reasoning = usage.get(REASONING)
            details = usage.get("output_tokens_details")
            if not _count(reasoning) and isinstance(details, dict):
                reasoning = details.get(REASONING)
            if _count(reasoning):
                snapshot[REASONING] = reasoning

    models = {}
    for snapshot in messages.values():
        if len(snapshot) == 1:
            continue
        counts = models.setdefault(snapshot["model"], dict.fromkeys((*FIELDS, "messages"), 0))
        for field in (*FIELDS, REASONING):
            if field in snapshot:
                counts[field] = counts.get(field, 0) + snapshot[field]
        counts["messages"] += 1
    return models


@contextmanager
def state_lock(path, *, blocking=True):
    """Hold a process lock across read, update and atomic replacement."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".lock", "a+b") as lock:
        lock.seek(0)
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK if blocking else msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(lock, fcntl.LOCK_EX | (0 if blocking else fcntl.LOCK_NB))
        except OSError as exc:
            if not blocking and exc.errno in (errno.EACCES, errno.EAGAIN):
                yield False
                return
            raise
        yield True


def write_atomic(path, doc):
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                         dir=os.path.dirname(path), delete=False) as stream:
            tmp = stream.name
            json.dump(doc, stream, indent=2, sort_keys=True)
        os.replace(tmp, path)
    finally:
        if tmp is not None and os.path.exists(tmp):
            os.unlink(tmp)
