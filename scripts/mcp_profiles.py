"""Resolve a session's MCP allowlist without editing client configuration."""
import json
import re
import subprocess
import tempfile
from pathlib import Path

DEFAULT = "minimal"
PROFILES = {
    "minimal": (),
    "development": ("technical_docs",),
    "github": ("technical_docs", "github"),
    "management": ("clickup",),
    "gamedev": ("technical_docs",),
    "full": ("technical_docs", "github", "clickup"),
}


def selected_servers(root, profile):
    if profile not in PROFILES:
        raise ValueError("Unknown MCP profile")
    registry = json.loads((root / "registry/integrations.json").read_text(encoding="utf-8"))
    servers = registry["project_mcp"]
    return {name: servers[name] for name in PROFILES[profile]}


def matches_endpoint(expected, url):
    return isinstance(url, str) and url.rstrip("/") == expected["url"].rstrip("/")


def matches_codex_transport(expected, row):
    transport = row.get("transport")
    return (isinstance(transport, dict) and transport.get("type") == "streamable_http"
            and expected.get("type") == "http"
            and matches_endpoint(expected, transport.get("url")))


def launch_claude(cmd, target, environ, desired):
    servers = {}
    if desired:
        config = target / ".mcp.json"
        if config.is_file():
            try:
                data = json.loads(config.read_text(encoding="utf-8"))
                servers = data.get("mcpServers", {}) if isinstance(data, dict) else None
            except ValueError:
                raise ValueError("Invalid project MCP configuration") from None
            if not isinstance(servers, dict):
                raise ValueError("Invalid project MCP configuration")
    selected = {}
    for name, expected in desired.items():
        # Reuse project HTTP settings for the approved endpoint, including environment references.
        selected[name] = next(
            (entry for entry in servers.values()
             if isinstance(entry, dict)
             and matches_endpoint(expected, entry.get("url"))
             and entry.get("type", "http") == "http"),
            expected,
        )
    with tempfile.TemporaryDirectory(prefix="agent-hub-mcp-") as folder:
        config = Path(folder) / "mcp.json"
        config.write_text(json.dumps({"mcpServers": selected}), encoding="utf-8")
        env = {**environ, "ENABLE_CLAUDEAI_MCP_SERVERS": "false"}
        return subprocess.call([*cmd, "--strict-mcp-config", "--mcp-config", str(config)],
                               cwd=target, env=env)


def codex_query(executable, target, environ, args):
    try:
        result = subprocess.run([executable, *args], cwd=target, env=environ,
                                capture_output=True, timeout=20)
    except subprocess.TimeoutExpired:
        raise ValueError("Codex configuration inspection timed out") from None
    if result.returncode:
        raise ValueError("Codex configuration inspection failed")
    return result.stdout


def codex_inventory(query, flags):
    output = query(["mcp", "list", "--json", *flags])
    try:
        rows = json.loads(output)
        inventory = {}
        if not isinstance(rows, list):
            raise ValueError
        for row in rows:
            name = row["name"]
            if (not isinstance(name, str) or name in inventory
                    or type(row["enabled"]) is not bool):
                raise ValueError
            inventory[name] = row
        return inventory
    except (ValueError, KeyError, TypeError):
        raise ValueError("Unexpected Codex MCP inventory") from None


def codex_flags(executable, target, environ, desired, *, query=None):
    if query is None:
        def query(args):
            return codex_query(executable, target, environ, args)
    flags = ["--disable", "apps", "--disable", "plugins"]
    feature_rows = query(["features", "list", *flags])
    feature_states = {fields[0]: fields[-1] for line in feature_rows.splitlines()
                      if (fields := line.split()) and fields[0] in (b"apps", b"plugins")}
    if feature_states != {b"apps": b"false", b"plugins": b"false"}:
        raise ValueError("Codex Apps and plugins could not be disabled")
    before = codex_inventory(query, flags)
    keep = {}
    for name, expected in desired.items():
        candidates = [candidate for candidate, row in before.items()
                      if matches_codex_transport(expected, row)]
        if name in before and name not in candidates:
            if before[name]["enabled"]:
                raise ValueError(f"Codex MCP server {name} does not match the registered endpoint")
            continue
        if candidates:
            # A user-disabled integration stays disabled. Aliases share one provider slot.
            candidate = next((c for c in candidates if before[c]["enabled"]), None)
            if candidate:
                keep[candidate] = expected
        else:
            flags += ["-c", f"mcp_servers.{name}.url={expected['url']}"]
            keep[name] = expected
    for name, row in before.items():
        if row["enabled"] and name not in keep:
            if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
                raise ValueError("Cannot safely override a Codex MCP server name")
            flags += ["-c", f"mcp_servers.{name}.enabled=false"]
    after = codex_inventory(query, flags)
    if {name for name, row in after.items() if row["enabled"]} != set(keep):
        raise ValueError("Codex MCP profile could not be applied")
    if any(not matches_codex_transport(expected, after[name]) for name, expected in keep.items()):
        raise ValueError("Effective Codex MCP transport or endpoint differs from the registry")
    return flags
