"""Project-local installation; never execute upstream code automatically."""
import hashlib
import importlib.util
import json
import os
import re
import shutil
import stat
import subprocess
import time
from pathlib import Path
from urllib.parse import urlsplit

try:
    from .mcp_profiles import DEFAULT, PROFILES
    from .integrations import approved_files, mcp_config, plan_external
    from . import model_policy as mp
    from . import hooks_manager as hm
except ImportError:
    import hooks_manager as hm
    from mcp_profiles import DEFAULT, PROFILES
    from integrations import approved_files, mcp_config, plan_external
    import model_policy as mp

MERGED = (".mcp.json", ".claude/settings.json", "MODEL_POLICY.json")
POLICY_REL = "MODEL_POLICY.json"
INCOMING = ".agent-hub/incoming"
BACKUPS = ".agent-hub/backups"
ENABLED_REL = ".agent-hub/enabled.json"
CATALOG_TEMPLATE = "templates/agent-hub/catalog.py"


class PolicyConflictError(ValueError):
    """Project configuration conflicts with the model policy; nothing was written."""


def lp(path):
    """Extended-length path on Windows so deep catalog paths do not hit MAX_PATH."""
    path = Path(path)
    prefix = '\\\\?\\'
    if os.name == "nt" and path.is_absolute() and not str(path).startswith(prefix):
        return Path(prefix + str(path))
    return path


def digest(data):
    return hashlib.sha256(data).hexdigest()


MANIFEST = ".agent-hub/manifest.json"
PENDING = ".agent-hub/installation-pending"
SHA256 = re.compile(r"[0-9a-f]{64}")


def hub_revision(root):
    """Describe the source checkout. A commit alone does not identify local edits."""
    root = Path(root).resolve()
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}
    env["GIT_OPTIONAL_LOCKS"] = "0"
    # Preserve an explicit sandbox allowlist for this exact checkout only.
    config = ["-c", "core.fsmonitor=false"]
    count = os.environ.get("GIT_CONFIG_COUNT", "")
    for index in range(int(count)) if count.isascii() and count.isdecimal() and len(count) < 4 else ():
        key = os.environ.get(f"GIT_CONFIG_KEY_{index}", "")
        value = os.environ.get(f"GIT_CONFIG_VALUE_{index}")
        if (key.lower() == "safe.directory" and value
                and Path(value).is_absolute() and Path(value) == root):
            config += ["-c", f"safe.directory={root.as_posix()}"]
            break

    def git(*args):
        return subprocess.run(
            ["git", *config, "-C", str(root), *args],
            env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True,
        ).stdout

    try:
        top = Path(os.fsdecode(git("rev-parse", "--show-toplevel").rstrip(b"\r\n")))
        if top.resolve() != root:
            return {"commit": None, "state": "unverified"}
        commit = git("rev-parse", "--verify", "HEAD^{commit}").strip().decode("ascii")
        if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", commit):
            return {"commit": None, "state": "unverified"}
        status = git("status", "--porcelain=v1", "-z", "--untracked-files=all", "--ignore-submodules=none")
        ignored = git("ls-files", "--others", "--ignored", "--exclude-standard", "--",
                      "AGENTS.md", "CLAUDE.md", "MODEL_POLICY.json", "registry",
                      ":(glob).claude/**/*.py", ":(glob).claude/**/*.md", ".claude/settings.json",
                      ":(glob)skills/*/SKILL.md", ":(glob)scripts/*.py",
                      "templates/PHASE_REPORT.md", "templates/codex/config.toml",
                      CATALOG_TEMPLATE, "tools/pixel-art",
                      ":(exclude,glob)tools/pixel-art/**/__pycache__/**")
        index = git("ls-files", "-v", "-z").split(b"\0")
        hidden = any(row[:1].islower() or row.startswith(b"S ") for row in index)
        return {"commit": commit, "state": "modified" if status or ignored or hidden else "clean"}
    except (OSError, ValueError, subprocess.CalledProcessError):
        return {"commit": None, "state": "unverified"}


def checked_path(target, rel, *, directory=False):
    """Resolve a portable project-relative path without traversing reparse points."""
    if (not isinstance(rel, str) or not rel or re.search(r'[\\:<>"|?*\x00-\x1f]', rel)
            or any(not part or part.casefold() in (".", "..", ".git") or part.endswith((" ", "."))
                   or re.fullmatch(r"(?i)(CON|PRN|AUX|NUL|COM[1-9???]|LPT[1-9???])(?:\..*)?", part)
                   for part in rel.split("/"))):
        raise ValueError(f"Unsafe path: {rel!r}")
    path = lp(target)
    parts = rel.split("/")
    for index, part in enumerate(parts):
        path /= part
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        is_directory = directory or index < len(parts) - 1
        expected = stat.S_ISDIR if is_directory else stat.S_ISREG
        if (info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
                if os.name == "nt" else stat.S_ISLNK(info.st_mode)) or not expected(info.st_mode) or (not is_directory and info.st_nlink != 1):
            raise ValueError(f"Unsafe path: {rel!r}")
    return path


def managed_path(rel):
    if not isinstance(rel, str) or not (
        rel in {"AGENTS.md", "CLAUDE.md", POLICY_REL, ".codex/config.toml",
                ".agent-hub/README.md", ".agent-hub/external-catalog.json",
                "docs/reports/PHASE_REPORT_TEMPLATE.md"}
        or rel.startswith((".claude/hooks/", ".claude/agents/", ".claude/skills/",
                           ".agents/skills/", ".agent-hub/catalog/", ".agent-hub/bin/",
                           "tools/pixel-art/"))
    ):
        raise ValueError(f"Invalid managed path: {rel!r}")
    return rel


def read_managed_manifest(target):
    path = checked_path(target, MANIFEST)
    manifest = json.loads(path.read_text(encoding="utf-8"))
    validate_manifest_files(target, manifest)
    return manifest


def validate_manifest_files(target, manifest):
    if not isinstance(manifest, dict) or not isinstance(manifest.get("files"), dict):
        raise ValueError("Invalid Agent Hub manifest")
    names = set()
    for rel, checksum in manifest["files"].items():
        checked_path(target, managed_path(rel) if rel not in MERGED else rel)
        if rel.casefold() in names or not isinstance(checksum, str) or not SHA256.fullmatch(checksum):
            raise ValueError("Invalid Agent Hub manifest file entry")
        names.add(rel.casefold())


def require_consistent(target):
    if checked_path(target, PENDING).exists():
        raise ValueError("Incomplete Agent Hub file operation; operator recovery required")


def file_bytes(path):
    return path.read_bytes() if path.is_file() else None


def write_value(path, value):
    if value is None:
        path.unlink(missing_ok=True)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(value)


def apply_file_changes(target, changes, *, backup=False):
    """Preflight all paths and restore original bytes if an in-process write fails."""
    require_consistent(target)
    paths = {rel: checked_path(target, rel) for rel in changes}
    originals = {rel: file_bytes(path) for rel, path in paths.items()}
    changes = {rel: value for rel, value in changes.items() if value != originals[rel]}
    if not changes:
        return None
    backup_id = None
    backup_files = {}
    if backup:
        stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
        backup_id, n = stamp, 1
        while checked_path(target, f"{BACKUPS}/{backup_id}", directory=True).exists():
            backup_id, n = f"{stamp}-{n}", n + 1
        folder = f"{BACKUPS}/{backup_id}"
        entries = {}
        for rel, value in changes.items():
            old = originals[rel]
            entries[rel] = {"before": digest(old) if old is not None else None,
                            "after": digest(value) if value is not None else None}
            if old is not None:
                backup_files[checked_path(target, f"{folder}/files/{rel}")] = old
        manifest = file_bytes(checked_path(target, MANIFEST))
        manifest_after = changes.get(MANIFEST, manifest)
        metadata = {"schema": 2, "files": entries,
                    "manifest_after": digest(manifest_after) if manifest_after is not None else None}
        backup_files[checked_path(target, f"{folder}/meta.json")] = (
            json.dumps(metadata, indent=2) + "\n").encode()
    marker = checked_path(target, PENDING)
    marker.parent.mkdir(parents=True, exist_ok=True)
    with marker.open("xb") as stream:
        stream.write((backup_id or "no backup").encode("ascii"))
    try:
        if any(file_bytes(checked_path(target, rel)) != old for rel, old in originals.items()):
            raise ValueError("Project files changed during file operation; retry")
        for path, value in backup_files.items():
            write_value(path, value)
    except (OSError, ValueError):
        marker.unlink()
        raise
    attempted = []
    try:
        for rel, value in changes.items():
            attempted.append(rel)
            write_value(checked_path(target, rel), value)
    except (OSError, ValueError):
        try:
            for rel in reversed(attempted):
                write_value(checked_path(target, rel), originals[rel])
        except (OSError, ValueError) as recovery_error:
            raise ValueError("Recovery failed; launch blocked by installation-pending") from recovery_error
        marker.unlink()
        raise
    marker.unlink()
    if backup_id:
        _prune_backups(checked_path(target, BACKUPS, directory=True))
    return backup_id


def default_home():
    return Path.home()


def default_runner(args, cwd=None, env=None, timeout=120):
    return subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=timeout)


# ---------------------------------------------------------------- MCP helpers
def norm_name(name):
    name = str(name).lower().strip()
    if name.startswith("claude.ai "):
        name = name[len("claude.ai "):]
    return re.sub(r"[^a-z0-9]", "", name)


def norm_url(value):
    if not isinstance(value, str):
        return None
    value = value.strip()
    if not re.match(r"(?i)^https?://", value):
        return None
    parts = urlsplit(value)
    return f"{parts.scheme.lower()}://{(parts.netloc or '').lower()}{parts.path.rstrip('/')}"


def parse_mcp_list(text):
    """Parse `claude mcp list` lines `name: target - status` into {name: target}."""
    found = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.lower().startswith("checking mcp"):
            continue
        name, sep, rest = line.partition(": ")
        if not sep:
            continue
        target = rest.rpartition(" - ")[0] if " - " in rest else rest
        found[name.strip()] = target.strip()
    return found


def _read_json(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _entry(config):
    if isinstance(config, dict):
        return norm_url(config.get("url"))
    return None


def existing_servers(target, home, runtime_scan, runner, which):
    """Return ({scope: {name: normalized_url|None}}, runtime_scan_status)."""
    scopes = {"project": {}, "local": {}, "user": {}, "runtime": {}}
    claude_json = _read_json(Path(home) / ".claude.json") or {}
    user = claude_json.get("mcpServers")
    for name, cfg in (user.items() if isinstance(user, dict) else []):
        scopes["user"][name] = _entry(cfg)
    projects = claude_json.get("projects")
    if isinstance(projects, dict):
        for spelling in {str(target), str(target).replace("\\", "/"), str(target).replace("/", "\\")}:
            local = (projects.get(spelling) or {}).get("mcpServers") if isinstance(projects.get(spelling), dict) else None
            for name, cfg in (local.items() if isinstance(local, dict) else []):
                scopes["local"][name] = _entry(cfg)
    status = "skipped"
    if runtime_scan and which("claude"):
        env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
        try:
            proc = runner([which("claude"), "mcp", "list"], cwd=str(target) if Path(target).is_dir() else None,
                          env=env, timeout=120)
            if proc.returncode != 0:
                status = f"unavailable: claude mcp list exited {proc.returncode}"
            else:
                for name, tgt in parse_mcp_list(proc.stdout or "").items():
                    scopes["runtime"][name] = norm_url(tgt.split()[0]) if tgt else None
                status = "ok"
        except subprocess.TimeoutExpired:
            status = "unavailable: timeout"
        except (OSError, subprocess.SubprocessError) as exc:
            status = f"unavailable: {type(exc).__name__}"
    return scopes, status


def plan_mcp(target, desired, home, runtime_scan, runner, which):
    mcp_path = Path(target) / ".mcp.json"
    project_cfg, project_servers = {}, {}
    if mcp_path.exists():
        try:
            project_cfg = json.loads(mcp_path.read_text(encoding="utf-8"))
        except ValueError as exc:
            raise ValueError(f"Invalid JSON in existing .mcp.json: {exc}")
        project_servers = project_cfg.get("mcpServers", {}) if isinstance(project_cfg, dict) else None
        if not isinstance(project_cfg, dict) or not isinstance(project_servers, dict):
            raise ValueError("Existing .mcp.json must be an object with an mcpServers object")
    scopes, scan = existing_servers(target, home, runtime_scan, runner, which)
    scopes["project"] = {n: _entry(c) for n, c in project_servers.items()}
    report = {"added": [], "skipped": {}, "preserved": sorted(project_servers), "conflicts": [],
              "runtime_scan": scan}
    for name, cfg in desired.items():
        if name in project_servers:
            if project_servers[name] != cfg:
                report["conflicts"].append(f"{name}: project config differs from hub config; kept project config")
            continue
        url, hit = _entry(cfg), None
        for scope in ("project", "local", "user", "runtime"):
            for other, other_url in scopes[scope].items():
                if norm_name(other) == norm_name(name) or (url and other_url == url):
                    hit = f"{scope}:{other}"
                    break
            if hit:
                break
        if hit:
            report["skipped"][name] = f"duplicate of {hit}"
        else:
            report["added"].append(name)
    new_cfg = None
    if report["added"]:
        new_cfg = dict(project_cfg)
        servers = dict(project_servers)
        for name in report["added"]:
            servers[name] = desired[name]
        new_cfg["mcpServers"] = servers
    return report, new_cfg


# ------------------------------------------------------------ settings merge
def merge_settings(existing_bytes, hub_bytes, previous_digest):
    """Return (new_bytes_or_None, status, problems)."""
    if existing_bytes is None:
        return hub_bytes, "created", []
    if previous_digest is not None and digest(existing_bytes) == previous_digest:
        return (None if existing_bytes == hub_bytes else hub_bytes), "unchanged" if existing_bytes == hub_bytes else "updated", []
    try:
        settings = json.loads(existing_bytes.decode("utf-8"))
    except ValueError as exc:
        return None, "invalid", [f"Invalid JSON in .claude/settings.json: {exc}"]
    if not isinstance(settings, dict):
        return None, "invalid", [".claude/settings.json must be a JSON object"]
    problems = []
    original = json.dumps(settings, sort_keys=True)
    if "model" not in settings:
        settings["model"] = "opus"
    elif settings["model"] != "opus":
        problems.append(f"Policy conflict: project settings model is {settings['model']!r}, policy requires opus")
    env = settings.get("env")
    if env is None:
        env = settings["env"] = {}
    if not isinstance(env, dict):
        problems.append("Policy conflict: settings env is not an object")
    else:
        for key in mp.FORBIDDEN_ENV:
            if key in env:
                problems.append(f"Policy conflict: project settings env sets forbidden {key}")
        if mp.SUBAGENT_ENV not in env:
            env[mp.SUBAGENT_ENV] = "sonnet"
        elif env[mp.SUBAGENT_ENV] not in mp.EXECUTORS:
            problems.append(f"Policy conflict: project settings env.{mp.SUBAGENT_ENV} is {env[mp.SUBAGENT_ENV]!r}, policy allows only sonnet or haiku")
    covered, incompatible = mp.guard_configuration(settings)
    if incompatible:
        problems.append("Policy conflict: incompatible model_guard registration")
    elif not covered:
        hooks = settings.setdefault("hooks", {})
        if not isinstance(hooks, dict) or not isinstance(hooks.setdefault("PreToolUse", []), list):
            problems.append("Policy conflict: settings hooks.PreToolUse is not a list")
        else:
            hooks["PreToolUse"].append(json.loads(json.dumps(mp.GUARD_ENTRY)))
    if problems:
        return None, "conflict", problems
    if json.dumps(settings, sort_keys=True) == original:
        return None, "unchanged", []
    return (json.dumps(settings, indent=2, ensure_ascii=False) + "\n").encode("utf-8"), "merged", []


def merge_policy(existing_bytes, hub_bytes, previous_digest, previous_overrides):
    """Central MODEL_POLICY.json plus the project's own values for tunable keys only.

    Returns (bytes, report, overrides). Central keys (models, efforts, concurrency caps,
    mandatory skills) always come from the hub; invalid project values are dropped."""
    hub = json.loads(hub_bytes.decode("utf-8"))
    overrides = dict(previous_overrides) if isinstance(previous_overrides, dict) else {}
    reset = []
    if existing_bytes is not None and digest(existing_bytes) != previous_digest:
        try:
            current = json.loads(existing_bytes.decode("utf-8"))
        except ValueError as exc:
            raise PolicyConflictError(f"Install stopped, nothing written: invalid JSON in MODEL_POLICY.json: {exc}")
        if not isinstance(current, dict):
            raise PolicyConflictError("Install stopped, nothing written: MODEL_POLICY.json must be a JSON object")
        overrides = {k: current[k] for k in mp.TUNABLE_KEYS if k in current and current[k] != hub.get(k)}
        reset = sorted(k for k in current if k not in mp.TUNABLE_KEYS and current[k] != hub.get(k))
    merged, rejected = dict(hub), []
    for key in sorted(overrides):
        trial = dict(merged, **{key: overrides[key]})
        if mp.validate_policy(trial):
            rejected.append(key)
        else:
            merged = trial
    overrides = {k: v for k, v in overrides.items() if k not in rejected}
    data = hub_bytes if not overrides else (json.dumps(merged, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    return data, {"preserved": sorted(overrides), "rejected": rejected, "reset_to_central": reset}, overrides


def load_catalog_module(root):
    """Load the project-side helper template (shared enable transform)."""
    path = Path(root) / CATALOG_TEMPLATE
    if not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location("agent_hub_catalog_template", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _read_enabled(target):
    data = _read_json(Path(target) / ENABLED_REL)
    return data if data is not None else {}


def _prune_backups(base, keep=5):
    backups = []
    for candidate in base.iterdir():
        if not re.fullmatch(r"[0-9]{8}T[0-9]{6}Z(?:-[0-9]+)?", candidate.name):
            continue
        try:
            info = candidate.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISDIR(info.st_mode) and not (
            os.name == "nt" and info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ):
            backups.append(candidate)
    for old in sorted(backups, reverse=True)[keep:]:
        shutil.rmtree(old, ignore_errors=True)


def install(root, target, profile=None, fetch_external=False, *, home=None,
            runtime_scan=False, runner=None, which=None, mcp_profile=None):
    root, target = Path(root).resolve(), Path(target).resolve()
    if target == root or root in target.parents and target.parent != root / "workspaces":
        # Nested workspaces are supported, but never overwrite the hub itself.
        if target == root or root / "external" in target.parents:
            raise ValueError("Unsafe installation target")
    ltarget = lp(target)
    manifest_path = ltarget / ".agent-hub/manifest.json"
    def safe_path(rel):
        return checked_path(target, rel)

    require_consistent(target)
    previous = read_managed_manifest(target) if safe_path(MANIFEST).exists() else {"files": {}}
    for rel in (".claude/settings.json", hm.STATE_REL, ENABLED_REL, ".agent-hub/bin/catalog.py"):
        safe_path(rel)
    if profile is None:
        profile = previous.get("profile") if manifest_path.exists() else "core"
        if profile not in ("full", "core"):
            raise ValueError("Missing or unknown installation profile in manifest; review it before proceeding")
    mcp_profile = mcp_profile or previous.get("mcp_profile", DEFAULT)
    if profile not in ("full", "core"):
        raise ValueError("Unknown installation profile")
    if not isinstance(mcp_profile, str) or mcp_profile not in PROFILES:
        raise ValueError("Unknown MCP profile")
    home = default_home() if home is None else home
    runner = runner or default_runner
    which = which or shutil.which
    if fetch_external and profile == "full":
        try:
            subprocess.run(["git", "-C", str(root), "submodule", "update", "--init"], check=True)
        except (subprocess.CalledProcessError, OSError):
            pass  # reported below as external: unavailable (submodules not initialized)
    revision = hub_revision(root)
    files = {}
    def add(rel, data):
        files[str(rel).replace("\\", "/")] = data
    for rel in ("AGENTS.md", "CLAUDE.md", mp.HOOK_REL, ".claude/hooks/token_usage.py"):
        add(rel, (root / rel).read_bytes())
    for src in sorted((root / ".claude/agents").glob("*.md")):
        add(src.relative_to(root), src.read_bytes())
    own_skills = set()
    for folder in ("skills",):
        for src in sorted((root / folder).glob("*/SKILL.md")):
            own_skills.add(src.parent.name)
            for runtime in (".claude/skills", ".agents/skills"):
                add(f"{runtime}/{src.parent.name}/SKILL.md", src.read_bytes())
    if profile == "full":
        for rel, data in approved_files(root).items():
            if rel in files:
                raise ValueError("External skill conflicts with hub skill: " + rel)
            add(rel, data)
            parts = rel.split("/")
            own_skills.add(parts[2])
    catalog = []
    legacy = profile == "full" and not (root / "registry/external_capabilities.json").is_file()
    if legacy:  # superseded by the approved registry when present (also avoids a slow tree scan)
        for repo in sorted((root / "external").iterdir()) if (root / "external").exists() else []:
            if not repo.is_dir() or repo.is_symlink():
                continue
            for src in sorted(repo.rglob("SKILL.md")):
                if src.is_symlink() or not src.is_file() or ".git" in src.relative_to(repo).parts:
                    continue
                catalog.append({"source": repo.name, "path": src.relative_to(repo).as_posix(), "status": "review-required"})
    if legacy or profile != "full":
        add(".agent-hub/external-catalog.json", (json.dumps(catalog, indent=2)+"\n").encode())
    add(".agent-hub/README.md", b"# Agent Hub\nOwn agents and skills are installed. Approved external skills are active or searchable via .agent-hub/bin/catalog.py; Use the hub launch command for MCP profiles. Integrations require their own authentication.\n")
    codex_template = root / "templates/codex/config.toml"
    if codex_template.is_file():
        add(".codex/config.toml", codex_template.read_bytes())
    project = _read_json(safe_path("project.json")) or {}
    if project.get("kind") == "godot" or safe_path("project.godot").is_file():
        prefix = "tools/pixel-art"
        paths = [
            "README.md", "requirements.txt", "sprites.py",
            "demo/project.godot", "demo/check_import.gd",
            "demo/creature.png", "demo/creature-sheet.png", "demo/palette.json",
            "demo/frames/00.txt", "demo/frames/01.txt", "demo/frames/02.txt", "demo/frames/03.txt",
        ]
        for name in paths:
            rel = f"{prefix}/{name}"
            add(rel, (root / rel).read_bytes())
    prev_files = previous.get("files", {})
    prev_ext = previous.get("external", {}) if isinstance(previous.get("external"), dict) else {}
    policy_path = safe_path(POLICY_REL)
    if policy_path.exists() and not policy_path.is_file():
        raise ValueError("Unsafe path: " + POLICY_REL)
    policy_bytes, policy_report, policy_overrides = merge_policy(
        policy_path.read_bytes() if policy_path.exists() else None, (root / POLICY_REL).read_bytes(),
        prev_files.get(POLICY_REL), previous.get("policy_overrides"))
    add(POLICY_REL, policy_bytes)

    # --- external capabilities (verified against registry hashes and pinned commits)
    ext_meta, groups, enabled_targets = {}, {}, {}
    ext = {"active_skills": 0, "catalog_skills": 0, "catalog_agents": 0, "skipped": {},
           "status": "skipped: profile core"}
    plan = None
    if profile == "full":
        try:
            executors = mp.load_json(root / "MODEL_POLICY.json").get("executors", ["sonnet", "haiku"])
        except (OSError, ValueError):
            executors = ["sonnet", "haiku"]
        plan = plan_external(root, own_skills, executors)
        ext.update({k: plan[k] for k in ("active_skills", "catalog_skills", "catalog_agents", "skipped", "status")})
    carry = set()
    if plan is not None and plan["status"] == "ok":
        for rel, data in plan["files"].items():
            if rel not in files:
                add(rel, data)
                ext_meta[rel] = plan["meta"][rel]
        index = "".join(json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n" for e in plan["index"])
        add(".agent-hub/catalog/index.jsonl", index.encode("utf-8"))
        carry = {rel for rel, m in prev_ext.items() if m.get("id") in plan["skipped"]}
        helper = load_catalog_module(root)
        if helper is not None:
            add(".agent-hub/bin/catalog.py", (root / CATALOG_TEMPLATE).read_bytes())
            _, default_effort = helper.policy(root)
            skills = helper.mandatory_skills(root)
            for iid in sorted(_read_enabled(target)):
                item = plan["catalog"].get(iid)
                if not item:
                    continue
                targets = helper.enable_targets({"kind": item["kind"], "name": item["name"]},
                                                item["files"], default_effort, skills)
                enabled_targets[iid] = targets
                for rel, data in targets.items():
                    add(rel, data)
                    fname = "agent.md" if item["kind"] == "agent" else rel.split("/", 3)[3]
                    ext_meta[rel] = item["meta"][fname]
    elif profile == "full" or previous.get("external"):
        carry = set(prev_ext) | {r for r in prev_files if r.startswith(".agent-hub/catalog/")
                                 or r == ".agent-hub/bin/catalog.py"}
        if (ltarget / ".agent-hub/bin/catalog.py").is_file() and (root / CATALOG_TEMPLATE).is_file():
            carry.discard(".agent-hub/bin/catalog.py")
            add(".agent-hub/bin/catalog.py", (root / CATALOG_TEMPLATE).read_bytes())
    # --- hooks (registry-driven; ECC files verified against pinned commit and sha256)
    hplan = hm.plan_hooks(root, target, profile, prev_files, home)
    for rel, data in hplan["files"].items():
        add(rel, data)
        if rel in hplan["meta"]:
            ext_meta[rel] = hplan["meta"][rel]
    carry = set(carry) | hplan["carry"]
    for rel, dest in (("scripts/phase_report.py", ".agent-hub/bin/phase_report.py"),
                      ("scripts/delegation.py", ".agent-hub/bin/delegation.py"),
                      ("scripts/delegation_contract.py", ".agent-hub/bin/delegation_contract.py"),
                      ("scripts/mcp_profiles.py", ".agent-hub/bin/mcp_profiles.py"),
                      ("templates/PHASE_REPORT.md", "docs/reports/PHASE_REPORT_TEMPLATE.md")):
        if (root / rel).is_file():
            add(dest, (root / rel).read_bytes())
    if plan is not None:
        for rel in ext_meta:
            if rel.startswith((".claude/skills/", ".agents/skills/")):
                groups.setdefault("/".join(rel.split("/")[:3]), []).append(rel)

    # --- preflight: settings and MCP (nothing is written if this fails)
    settings_path = safe_path(".claude/settings.json")
    if settings_path.exists() and not settings_path.is_file():
        raise ValueError("Unsafe path: .claude/settings.json")
    existing_settings = settings_path.read_bytes() if settings_path.exists() else None
    new_settings, settings_status, problems = merge_settings(
        existing_settings, (root / ".claude/settings.json").read_bytes(), prev_files.get(".claude/settings.json"))
    if problems:
        raise PolicyConflictError("Install stopped, nothing written: " + "; ".join(problems))
    new_settings = hm.finalize_settings(existing_settings, new_settings, hplan)
    if new_settings is not None and settings_status == "unchanged":
        settings_status = "merged"
    mcp_report = {"added": [], "skipped": {}, "preserved": [], "conflicts": [], "runtime_scan": "skipped"}
    new_mcp = None
    mcp_path = safe_path(".mcp.json")
    if mcp_path.exists() and not mcp_path.is_file():
        raise ValueError("Unsafe path: .mcp.json")
    if profile == "full" and mcp_profile == "full":
        legacy_servers = mcp_config(root)["mcpServers"]
        mcp_report, new_mcp = plan_mcp(target, legacy_servers, home, runtime_scan, runner, which)
    mcp_report["profile"] = mcp_profile
    conflicts = []
    for rel, data in files.items():
        p = safe_path(rel)
        if p.exists() and not p.is_file():
            raise ValueError(f"Unsafe path: {rel}")
        if (rel != POLICY_REL and p.exists() and p.read_bytes() != data
                and prev_files.get(rel) != digest(p.read_bytes())):
            conflicts.append(rel)
    # A skill directory is staged as a whole: never mix hub files into a foreign directory.
    for prefix, rels in groups.items():
        folder = ltarget / prefix
        owned = any(r.startswith(prefix + "/") for r in prev_files)
        extra = False
        if folder.is_dir() and not owned:
            present = {q.relative_to(ltarget).as_posix() for q in folder.rglob("*") if q.is_file()}
            extra = bool(present - set(rels))
        if extra or any(r in conflicts for r in rels):
            conflicts += [r for r in rels if r not in conflicts]
    for rel in conflicts:
        safe_path(f"{INCOMING}/{rel}")

    changes = {}
    for rel, data in files.items():
        managed_path(rel)
        dest = f"{INCOMING}/{rel}" if rel in conflicts else rel
        changes[dest] = data
    for rel, want in prev_files.items():
        if rel not in files and rel not in carry and rel not in MERGED:
            current = file_bytes(safe_path(rel))
            if current is not None and digest(current) == want:
                changes[rel] = None
    if new_settings is not None:
        changes[".claude/settings.json"] = new_settings
    if new_mcp is not None:
        changes[".mcp.json"] = (json.dumps(new_mcp, indent=2, ensure_ascii=False) + "\n").encode()
    incoming_root = checked_path(target, INCOMING, directory=True)
    if incoming_root.is_dir():
        for folder, dirs, names in os.walk(incoming_root):
            for name in dirs:
                rel = (Path(folder) / name).relative_to(ltarget).as_posix()
                checked_path(target, rel, directory=True)
            for name in names:
                rel = (Path(folder) / name).relative_to(ltarget).as_posix()
                safe_path(rel)
                if rel.removeprefix(INCOMING + "/") not in conflicts:
                    changes[rel] = None
    merged = [rel for rel in MERGED if safe_path(rel).is_file() or changes.get(rel) is not None]
    manifest_files = {k: digest(v) for k, v in files.items() if k not in conflicts}
    manifest_ext = {k: v for k, v in ext_meta.items() if k not in conflicts}
    for rel in carry:
        if rel in prev_files and rel not in manifest_files:
            manifest_files[rel] = prev_files[rel]
            if rel in prev_ext:
                manifest_ext[rel] = prev_ext[rel]
    if enabled_targets:
        enabled = _read_enabled(target)
        for iid, targets in enabled_targets.items():
            record = enabled.get(iid)
            if isinstance(record, dict):
                record["files"] = {r: digest(d) for r, d in targets.items()
                                   if r not in conflicts} | {r: h for r, h in record.get("files", {}).items()
                                                            if r in conflicts}
        changes[ENABLED_REL] = (json.dumps(enabled, indent=2, sort_keys=True) + "\n").encode()
    final_settings = new_settings if new_settings is not None else existing_settings
    settings_errors = mp.validate_settings(json.loads(final_settings))
    if settings_errors:
        raise PolicyConflictError("; ".join(settings_errors))
    if revision != hub_revision(root):
        raise ValueError("Hub revision changed during installation")
    changes[MANIFEST] = (json.dumps({
        "profile": profile, "mcp_profile": mcp_profile, "hub_revision": revision,
        "files": manifest_files, "merged": merged, "external": manifest_ext,
        "policy_overrides": policy_overrides,
    }, indent=2) + "\n").encode()
    backup_id = apply_file_changes(
        target, changes, backup=manifest_path.exists() or any(
            safe_path(rel).is_file() for rel in (".claude/settings.json", ".mcp.json", POLICY_REL)))
    return {"installed_files": len(manifest_files), "external_candidates": len(catalog),
            "external_activation": "review-required", "target": str(target),
            "conflicts": sorted(conflicts), "settings": settings_status, "policy": policy_report,
            "mcp": mcp_report,
            "external": ext, "backup": backup_id, "hooks": hplan["report"]}


def rollback(target, backup_id=None):
    """Restore verified backup entries while preserving local edits."""
    target = Path(target).resolve()
    require_consistent(target)
    base = checked_path(target, BACKUPS, directory=True)
    available = sorted((p.name for p in base.iterdir()
                        if re.fullmatch(r"[0-9]{8}T[0-9]{6}Z(?:-[0-9]+)?", p.name)
                        and checked_path(target, f"{BACKUPS}/{p.name}/meta.json").is_file()),
                       reverse=True) if base.is_dir() else []
    if not available:
        raise ValueError("No backups found")
    backup_id = available[0] if backup_id is None else backup_id
    if backup_id not in available:
        raise ValueError(f"Unknown backup {backup_id}")
    folder = f"{BACKUPS}/{backup_id}"
    meta = json.loads(checked_path(target, f"{folder}/meta.json").read_text(encoding="utf-8"))
    if not isinstance(meta, dict) or meta.get("schema") != 2 or not isinstance(meta.get("files"), dict):
        raise ValueError("Unsupported backup metadata; review legacy backups manually")
    current_manifest = file_bytes(checked_path(target, MANIFEST))
    if "manifest_after" not in meta or meta["manifest_after"] != (
        digest(current_manifest) if current_manifest is not None else None
    ):
        raise ValueError("Manifest changed since backup; review before restoring")
    if current_manifest is not None:
        validate_manifest_files(target, json.loads(current_manifest))
    changes, conflicts = {}, []
    special = {*MERGED, MANIFEST, hm.STATE_REL, ENABLED_REL}
    names = set()
    for rel, entry in meta["files"].items():
        if rel not in special:
            managed_path(rel.removeprefix(INCOMING + "/"))
        if (rel.casefold() in names or not isinstance(entry, dict) or set(entry) != {"before", "after"}
                or any(value is not None and (not isinstance(value, str) or not SHA256.fullmatch(value))
                       for value in entry.values())):
            raise ValueError("Invalid backup file metadata")
        names.add(rel.casefold())
        current = file_bytes(checked_path(target, rel))
        saved = file_bytes(checked_path(target, f"{folder}/files/{rel}"))
        if (digest(saved) if saved is not None else None) != entry["before"]:
            raise ValueError(f"Missing or changed backup source: {rel}")
        if rel == MANIFEST and saved is not None:
            validate_manifest_files(target, json.loads(saved))
        if (digest(current) if current is not None else None) != entry["after"]:
            if rel == MANIFEST:
                raise ValueError("Manifest changed since backup; review before restoring")
            conflicts.append(rel)
        else:
            changes[rel] = saved
    # A hook registration and its enable/disable state describe one local setting.
    if {".claude/settings.json", hm.STATE_REL}.intersection(conflicts):
        for rel in (".claude/settings.json", hm.STATE_REL):
            if rel in changes:
                del changes[rel]
                conflicts.append(rel)
    apply_file_changes(target, changes)
    return {"backup": backup_id,
            "restored": sorted(rel for rel, data in changes.items() if data is not None),
            "removed": sorted(rel for rel, data in changes.items() if data is None),
            "conflicts": sorted(conflicts)}
