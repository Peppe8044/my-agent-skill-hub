#!/usr/bin/env python3
"""PreToolUse guard: only the MODEL_POLICY.json executor models may run subagents.

Uses a shared standard-library counter copied into installed projects.
Exit 0 = allow (silent). Exit 2 = deny (reason on stderr). Fails closed.

Enforces admission against phase, session and per-profile executor budgets.
Reservations and transcript reconciliation share the project ledger lock.
Already-running agents can exceed their budgets between hook events.

Every delegation must target a project agent (.claude/agents) that preloads the mandatory
skills (MODEL_POLICY.json mandatory_agent_skills, token-budget always included) and whose
skill files exist; built-in, unknown and fork subagents cannot preload skills and are denied.
Missing or invalid policy values fall back to the central defaults below (fallback only:
MODEL_POLICY.json is the single source of truth), so an outdated project stays protected.

Budget CLI: model_guard.py --budget status | start-phase ID [--keep-if-same] |
            authorize-recovery N | release-pending SESSION PROFILE [--project PATH]
"""
import glob
import json
import os
from pathlib import Path
import re
import sys

from token_usage import REASONING, read_models, state_lock, write_atomic

# Keep this literal identical to scripts/model_policy.py (a test checks parity).
MODEL_RE = re.compile(r"(?m)^model:[ \t]*(\S+)[ \t]*$")
DEFAULT_EXECUTORS = {"sonnet", "haiku"}
DENIED_EFFORTS = ("xhigh", "max")
SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")
STATE_REL = os.path.join(".agent-hub", "budget", "state.json")
FIELDS = {"input": "input_tokens", "output": "output_tokens",
          "cache_creation": "cache_creation_input_tokens", "cache_read": "cache_read_input_tokens"}
DEFAULT_WEIGHTS = {"input": 1.0, "output": 1.0, "cache_creation": 1.0, "cache_read": 0.1}
DEFAULT_LIMITS = {"executor_budget_per_phase": 50000, "executor_budget_per_session": 50000,
                  "codex_budget_per_phase": 50000,
                  "executor_budget_reserve_per_active": 10000, "executor_budget_per_agent": 50000,
                  "default_parallel_agents": 1, "max_parallel_agents": 2}
MAX_PARALLEL_CAP = 2
REQUIRED_SKILL = "token-budget"
SKILLS_RE = re.compile(r"(?m)^skills:[ \t]*\n((?:[ \t]+-[ \t]*\S+[ \t]*(?:\n|$))+)")


def deny(reason):
    sys.stderr.write("model_guard: " + reason + "\n")
    return 2


def agent_front(path):
    with open(path, encoding="utf-8") as handle:
        text = handle.read().replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return ""
    parts = text.split("---\n", 2)
    return parts[1] if len(parts) == 3 else ""


def agent_model(path):
    match = MODEL_RE.search(agent_front(path))
    return match.group(1) if match else None


def agent_skills(path):
    match = SKILLS_RE.search(agent_front(path))
    return re.findall(r"-[ \t]*(\S+)", match.group(1)) if match else []


def mandatory_skills(policy):
    listed = policy.get("mandatory_agent_skills")
    names = [s for s in listed if isinstance(s, str)] if isinstance(listed, list) else []
    return [REQUIRED_SKILL] + [s for s in names if s != REQUIRED_SKILL]


def limit(policy, key):
    value = policy.get(key)
    if isinstance(value, bool) or not isinstance(value, int) or value < (0 if "reserve" in key else 1):
        value = DEFAULT_LIMITS[key]
    return min(value, MAX_PARALLEL_CAP) if key == "max_parallel_agents" else value


def load_policy(project):
    path = os.path.join(project, "MODEL_POLICY.json")
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    return data if isinstance(data, dict) else {}


# ------------------------------------------------------------------ budget ledger
def session_usage(transcript_path, record, weights):
    """Reconcile reservations against new agent IDs and retain known counts."""
    if not isinstance(transcript_path, str) or not transcript_path.endswith(".jsonl") \
            or not os.path.isfile(transcript_path):
        return False
    agents = record.setdefault("agents", {})
    pending = record.setdefault("pending", [])
    completed = set(record.get("completed", []))
    folder = os.path.join(transcript_path[:-len(".jsonl")], "subagents")
    stems = {os.path.splitext(path)[0].removesuffix(".meta")
             for path in glob.glob(os.path.join(folder, "agent-*"))
             if path.endswith((".jsonl", ".meta.json"))}
    for stem in sorted(stems):
        agent_id = os.path.basename(stem)[len("agent-"):]
        try:
            with open(stem + ".meta.json", encoding="utf-8") as handle:
                meta = json.load(handle)
        except (OSError, ValueError):
            meta = {}
        agent = agents.get(agent_id, {})
        profile = record.get("reported_profiles", {}).get(agent_id) or meta.get("agentType") or agent.get("profile")
        if not isinstance(profile, str) or not SAFE_NAME.fullmatch(profile):
            profile = None
        if profile in pending and not agent.get("profile"):
            pending.remove(profile)
        active = agent_id not in completed and not meta.get("finished", not agent.get("active", True))
        models = read_models(stem + ".jsonl") if os.path.isfile(stem + ".jsonl") else {}
        agents[agent_id] = {"profile": profile, "active": active,
                            "models": models or agent.get("models", {})}
    usage = {k: 0 for k in FIELDS}
    for agent in agents.values():
        counts = {}
        for model in agent["models"].values():
            for category, field in FIELDS.items():
                counts[category] = counts.get(category, 0) + model[field]
            if REASONING in model:
                counts[REASONING] = counts.get(REASONING, 0) + model[REASONING]
        for category, value in counts.items():
            usage[category] = usage.get(category, 0) + value
        agent["weighted"] = weighted(counts, weights)
    total = weighted(usage, weights)
    if total >= record.get("weighted", 0):
        record["usage"], record["weighted"] = usage, total
    record["main"] = read_models(transcript_path) or record.get("main", {})
    return True


def weighted(usage, weights):
    return int(round(sum(float(weights.get(k, DEFAULT_WEIGHTS[k])) * usage.get(k, 0) for k in FIELDS)))


def unique_state_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate budget state field")
    return fields


def validate_codex_entries(tasks):
    if not isinstance(tasks, dict):
        raise ValueError("invalid Codex ledger")
    for entry in tasks.values():
        if not isinstance(entry, dict) or not isinstance(entry.get("phase"), str):
            raise ValueError("invalid Codex ledger entry")
        reserved, charged = entry.get("reserved"), entry.get("charged")
        if (type(reserved) is not int or type(charged) is not int
                or min(reserved, charged) < 0 or (reserved and charged)
                or (reserved == 0 and entry.get("status") == "running")):
            raise ValueError("invalid Codex accounting")


def load_state(project):
    try:
        with open(os.path.join(project, STATE_REL), encoding="utf-8") as handle:
            state = json.load(handle, object_pairs_hook=unique_state_fields)
    except FileNotFoundError:
        state = {}
    if not isinstance(state, dict):
        raise ValueError("invalid budget state")
    validate_codex_entries(state.get("codex_tasks", {}))
    state.setdefault("phase", "unassigned")
    state.setdefault("sessions", {})
    state.setdefault("recovery_delegations", 0)
    state.setdefault("history", [])
    return state


def save_state(project, state):
    write_atomic(os.path.join(project, STATE_REL), state)


def phase_used(state):
    return sum(int(s.get("weighted") or 0) for s in state["sessions"].values())


def check_budget(event, project, policy):
    with state_lock(os.path.join(project, STATE_REL)):
        return _check_budget(event, project, policy)


def budget_weights(policy):
    weights = policy.get("budget_weights")
    return weights if isinstance(weights, dict) and set(weights) == set(FIELDS) else DEFAULT_WEIGHTS


def refresh(state, policy):
    for record in state["sessions"].values():
        session_usage(record.get("transcript"), record, budget_weights(policy))


def slots(record):
    return len(record.get("pending", [])) + sum(a["active"] for a in record.get("agents", {}).values())


def executor_slots(state):
    return sum(slots(record) for record in state["sessions"].values()) + sum(
        task["reserved"] > 0 for task in state.get("codex_tasks", {}).values()
    )


def reserved(record, reserve, profile=None):
    pending = record.get("pending", [])
    return reserve * (len(pending) if profile is None else pending.count(profile)) + sum(
        max(0, reserve - agent["weighted"])
        for agent in record.get("agents", {}).values()
        if agent["active"] and (profile is None or agent["profile"] in (None, profile))
    )


def profile_used(record, profile):
    return sum(a["weighted"] for a in record.get("agents", {}).values() if a["profile"] == profile)


def thresholds(record, key, used, cap):
    marks = record.setdefault("thresholds", {}).setdefault(key, {})
    notices = []
    for percent in (50, 75, 90):
        if used * 100 >= cap * percent and str(percent) not in marks:
            marks[str(percent)] = {"used": used, "limit": cap}
            action = "checkpoint: record progress and remaining work" if percent == 90 else "alert"
            notices.append(f"Budget {key} {percent}% {action} ({used}/{cap} weighted tokens).")
    return notices


def budget_notices(state, policy):
    notices = thresholds(state, "phase", phase_used(state), limit(policy, "executor_budget_per_phase"))
    for record in state["sessions"].values():
        notices += thresholds(record, "session", record.get("weighted", 0),
                              limit(policy, "executor_budget_per_session"))
        for profile in sorted({a["profile"] for a in record.get("agents", {}).values() if a["profile"]}):
            notices += thresholds(record, f"agent {profile}", profile_used(record, profile),
                                  limit(policy, "executor_budget_per_agent"))
    return notices


def session_record(event, state):
    transcript = event.get("transcript_path")
    session_id = event.get("session_id")
    if not session_id and isinstance(transcript, str):
        session_id = os.path.basename(transcript).removesuffix(".jsonl")
    if not isinstance(session_id, str) or not session_id:
        raise ValueError("missing session identifier")
    if any(session_id in entry.get("session_ids", []) for entry in state["history"]):
        raise ValueError("session belongs to an archived phase")
    record = state["sessions"].setdefault(session_id, {})
    if isinstance(transcript, str) and os.path.isfile(transcript):
        record["transcript"] = transcript
    return record


def _check_budget(event, project, policy):
    state = load_state(project)
    record = session_record(event, state)
    refresh(state, policy)
    notices = budget_notices(state, policy)
    save_state(project, state)

    max_parallel = min(limit(policy, "default_parallel_agents"), limit(policy, "max_parallel_agents"))
    total_slots = executor_slots(state)
    notice_text = " ".join(notices)
    prefix = notice_text + " " if notices else ""
    if total_slots >= max_parallel:
        return deny(prefix + "max_parallel_agents admission limit %d reached (MODEL_POLICY.json); %d active or pending"
                    % (max_parallel, total_slots))

    reserve = limit(policy, "executor_budget_reserve_per_active")
    profile = event["tool_input"]["subagent_type"]
    limits = (
        ("session", record.get("weighted", 0), reserved(record, reserve), "executor_budget_per_session"),
        ("phase " + state["phase"], phase_used(state), sum(reserved(r, reserve) for r in state["sessions"].values()),
         "executor_budget_per_phase"),
        ("agent " + profile, profile_used(record, profile), reserved(record, reserve, profile),
         "executor_budget_per_agent"),
    )
    for scope, used, outstanding, key in limits:
        cap = limit(policy, key)
        needed = outstanding + reserve
        if used >= cap or used + needed > cap:
            return deny(prefix + f"executor token budget for {scope} exhausted: {used} used + {needed} reserved "
                        f"against {cap} (MODEL_POLICY.json {key}).")
    transcript = event.get("transcript_path")
    if not isinstance(transcript, str) or not transcript.endswith(".jsonl") or not os.path.isfile(transcript):
        if state["recovery_delegations"] <= 0:
            return deny(prefix + "cannot measure executor token usage; user recovery is required with "
                        "`python scripts/hub.py budget authorize-recovery 1` (MODEL_POLICY.json)")
        state["recovery_delegations"] -= 1
    record.setdefault("pending", []).append(profile)
    save_state(project, state)
    if notices:
        print(json.dumps({"systemMessage": notice_text, "hookSpecificOutput": {
            "hookEventName": "PreToolUse", "additionalContext": notice_text}}))
    return 0


def reconcile(event, project):
    """Stop/SubagentStop checkpoint using the same transaction as admission."""
    transcript = event.get("transcript_path")
    if not isinstance(transcript, str) or not os.path.isfile(transcript):
        return []
    with state_lock(os.path.join(project, STATE_REL)):
        state, policy = load_state(project), load_policy(project)
        record = session_record(event, state)
        agent_path = event.get("agent_transcript_path")
        if event.get("hook_event_name") == "SubagentStop" and isinstance(agent_path, str):
            path = Path(agent_path)
            expected = Path(record["transcript"]).with_suffix("") / "subagents"
            if path.parent.resolve() != expected.resolve() or not path.name.startswith("agent-") \
                    or path.suffix != ".jsonl" or not path.is_file():
                raise ValueError("invalid subagent transcript")
            agent_id = path.stem[len("agent-"):]
            profile = event.get("agent_type")
            if isinstance(profile, str) and SAFE_NAME.fullmatch(profile):
                record.setdefault("reported_profiles", {})[agent_id] = profile
            completed = record.setdefault("completed", [])
            if agent_id not in completed:
                completed.append(agent_id)
        refresh(state, policy)
        notices = budget_notices(state, policy)
        save_state(project, state)
        return notices


# ------------------------------------------------------------------ model policy
def model_verdict(tool_input, project, policy):
    allowed = set(DEFAULT_EXECUTORS)
    executors = policy.get("executors")
    if isinstance(executors, list) and executors and all(isinstance(x, str) for x in executors):
        # A policy file can narrow the executors, never widen them beyond sonnet/haiku.
        allowed = set(executors) & DEFAULT_EXECUTORS
        if not allowed:
            return deny("MODEL_POLICY.json executors allow no sonnet/haiku model; blocked")
    subagent = tool_input.get("subagent_type")
    if subagent == "fork":
        return deny("fork subagents inherit the Opus parent; MODEL_POLICY.json allows only "
                    + "/".join(sorted(allowed)) + " executors")
    model = tool_input.get("model")
    if model is not None and (not isinstance(model, str) or model not in allowed):
        return deny("model %r is not allowed for subagents; MODEL_POLICY.json executors: %s"
                    % (model, ", ".join(sorted(allowed))))
    path = None
    if isinstance(subagent, str) and SAFE_NAME.fullmatch(subagent):
        candidate = os.path.join(project, ".claude", "agents", subagent + ".md")
        path = candidate if os.path.isfile(candidate) else None
    if path is None:
        return deny("subagent %r is not a project agent in .claude/agents; built-in and unknown "
                    "subagents cannot preload the mandatory skills and may inherit the Opus parent; "
                    "delegate to a project agent with model sonnet or haiku (MODEL_POLICY.json)"
                    % (subagent,))
    if model is None and agent_model(path) not in allowed:
        return deny("project agent %r has model %r outside MODEL_POLICY.json executors"
                    % (subagent, agent_model(path)))
    listed = agent_skills(path)
    missing = [s for s in mandatory_skills(policy) if s not in listed or not os.path.isfile(
        os.path.join(project, ".claude", "skills", s, "SKILL.md"))]
    if missing:
        return deny("project agent %r does not preload the mandatory skills %s (frontmatter `skills:` "
                    "and .claude/skills/<name>/SKILL.md); run hub.py update (MODEL_POLICY.json "
                    "mandatory_agent_skills)" % (subagent, ", ".join(missing)))
    return 0


def decide(event, project):
    if not isinstance(event, dict):
        return deny("malformed hook input; blocked (MODEL_POLICY.json)")
    if event.get("tool_name") not in ("Agent", "Task"):
        return 0
    tool_input = event.get("tool_input")
    if not isinstance(tool_input, dict):
        return deny("malformed tool_input; blocked (MODEL_POLICY.json)")
    if tool_input.get("effort") in DENIED_EFFORTS:
        return deny("effort %r is not allowed for subagents; MODEL_POLICY.json executor_efforts "
                    "allow only low, medium or high" % (tool_input["effort"],))
    policy = load_policy(project)
    verdict = model_verdict(tool_input, project, policy)
    if verdict:
        return verdict
    return check_budget(event, project, policy)


# ------------------------------------------------------------------ budget CLI
def budget_cli(argv):
    args, project = list(argv), os.getcwd()
    if "--project" in args:
        i = args.index("--project")
        project = args[i + 1]
        del args[i:i + 2]
    args = [a for a in args if a != "--keep-if-same"]
    with state_lock(os.path.join(project, STATE_REL)):
        return _budget_cli(args, project)


def _budget_cli(args, project):
    state, policy = load_state(project), load_policy(project)
    if args == ["status"]:
        refresh(state, policy)
        reserve = limit(policy, "executor_budget_reserve_per_active")
        used = phase_used(state)
        cap = limit(policy, "executor_budget_per_phase")
        print(json.dumps({"phase": state["phase"], "phase_used_weighted": used, "phase_budget": cap,
                          "phase_remaining": cap - used,
                          "session_budget": limit(policy, "executor_budget_per_session"),
                          "reserve_per_active": reserve,
                          "phase_reserved": sum(reserved(r, reserve) for r in state["sessions"].values()),
                          "weights": policy.get("budget_weights") or DEFAULT_WEIGHTS,
                          "agent_budget_per_session": limit(policy, "executor_budget_per_agent"),
                          "active_or_pending": executor_slots(state),
                          "codex_budget_per_phase": limit(policy, "codex_budget_per_phase"),
                          "codex_tasks": state.get("codex_tasks", {}),
                          "thresholds": state.get("thresholds", {}),
                          "sessions": state["sessions"], "recovery_delegations": state["recovery_delegations"],
                          "history": state["history"]}, indent=2, sort_keys=True))
        return 0
    if len(args) == 2 and args[0] == "start-phase":
        refresh(state, policy)
        if state["phase"] == args[1]:
            print("phase %s kept (%d weighted tokens used)" % (args[1], phase_used(state)))
            return 0
        if executor_slots(state):
            return deny("cannot change phase while executors are active or pending")
        if any(entry["phase"] == args[1] for entry in state["history"]):
            return deny("cannot reset an archived phase budget")
        if state["sessions"] or any(task["phase"] == state["phase"]
                                    for task in state.get("codex_tasks", {}).values()):
            state["history"].append({"phase": state["phase"], "used_weighted": phase_used(state),
                                     "sessions": len(state["sessions"]),
                                     "session_ids": sorted(state["sessions"])})
        state.update(phase=args[1], sessions={}, thresholds={}, recovery_delegations=0)
        save_state(project, state)
        print("phase %s started" % args[1])
        return 0
    if len(args) == 3 and args[0] == "release-pending":
        refresh(state, policy)
        pending = state["sessions"].get(args[1], {}).get("pending", [])
        if args[2] not in pending:
            return deny("no matching pending reservation")
        pending.remove(args[2])
        save_state(project, state)
        print("one pending reservation released")
        return 0
    if len(args) == 2 and args[0] == "authorize-recovery" and args[1].isdigit():
        state["recovery_delegations"] = int(args[1])
        save_state(project, state)
        print("recovery authorized for %s delegation(s)" % args[1])
        return 0
    sys.stderr.write("usage: model_guard.py --budget status | start-phase ID [--keep-if-same] | "
                     "authorize-recovery N | release-pending SESSION PROFILE [--project PATH]\n")
    return 2


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--budget"]:
        return budget_cli(argv[1:])
    try:
        event = json.loads(sys.stdin.read())
        project = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
        return decide(event, project)
    except Exception as exc:  # fail closed
        return deny("guard error (%s); blocked (MODEL_POLICY.json)" % type(exc).__name__)


if __name__ == "__main__":
    sys.exit(main())
