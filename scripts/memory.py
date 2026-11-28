#!/usr/bin/env python3
"""Per-project Agent Memory (rohitg00/agentmemory) config and local service management.

Local only: 127.0.0.1, no LLM/embedding provider keys, no capture hooks, no global state.
The engine home (~/.agentmemory/bin) is redirected into <project>/.agent-hub/memory/home.
"""
from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import time
import tomllib
import urllib.request
import zlib
from pathlib import Path

HOST = "127.0.0.1"
MEM_REL = ".agent-hub/memory"
GITIGNORE_LINES = (".agent-hub/memory/",)
SERVER_NAME = "agentmemory"
INSTANCE = "1"
INSTANCE_DIR = f"instance-{INSTANCE}"
PORT_BASE, PORT_SLOTS, PORT_STEP = 3200, 100, 10   # REST N, viewer N+2, engine ws N+46023
SYSTEM_ENV = {"PATH", "PATHEXT", "SYSTEMROOT", "WINDIR", "COMSPEC", "TEMP", "TMP",
              "LANG", "LC_ALL", "TERM"}


def mem_dir(target):
    return Path(target).resolve() / MEM_REL


def checkout(root):
    return Path(root).resolve() / "external" / "agentmemory"


def _port_free(port):
    for p in (port, port + 2, port + 46023):
        with socket.socket() as s:
            try:
                s.bind((HOST, p))
            except OSError:
                return False
    return True


def pick_port(target, taken=(), free=_port_free):
    """Deterministic per-project port (hash of the path), skipping ports in use or already taken."""
    start = zlib.crc32(str(Path(target).resolve()).lower().encode()) % PORT_SLOTS
    for i in range(PORT_SLOTS):
        port = PORT_BASE + ((start + i) % PORT_SLOTS) * PORT_STEP
        if port not in taken and free(port):
            return port
    raise RuntimeError("no free port for agentmemory")


def read_config(target):
    path = mem_dir(target) / "config.json"
    try:
        cfg = json.loads(path.read_text(encoding="utf-8"))
        return cfg if isinstance(cfg, dict) and type(cfg.get("port")) is int and 1024 <= cfg["port"] <= 19000 else None
    except (OSError, ValueError):
        return None


def mcp_entry(root, target, port):
    return {"command": "node",
            "args": [str(checkout(root) / "dist" / "cli.mjs"), "mcp"],
            "env": {"AGENTMEMORY_URL": f"http://{HOST}:{port}",
                    "AGENTMEMORY_DATA_DIR": str(mem_dir(target) / "data"),
                    "AGENTMEMORY_TOOLS": "core"}}


def _merge_mcp(path, entry):
    cfg = {}
    if path.exists():
        cfg = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(cfg, dict) or not isinstance(cfg.get("mcpServers", {}), dict):
            raise ValueError("Existing .mcp.json must be an object with an mcpServers object")
    servers = cfg.setdefault("mcpServers", {})
    if servers.get(SERVER_NAME) == entry:
        return False
    servers[SERVER_NAME] = entry
    path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return True


def _merge_gitignore(path):
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    missing = [x for x in GITIGNORE_LINES if x not in lines]
    if missing:
        path.write_text("\n".join(lines + missing) + "\n", encoding="utf-8")
    return bool(missing)


def configure(root, target, port=None, taken=(), *, claude=True):
    """Idempotent: config.json (port kept once chosen), .mcp.json entry, .gitignore lines. Never starts the service."""
    target = Path(target).resolve()
    md = mem_dir(target)
    for sub in ("data", "home"):
        (md / sub).mkdir(parents=True, exist_ok=True)
    old = read_config(target)
    port = port or (old or {}).get("port") or pick_port(target, taken)
    if not 1024 <= int(port) <= 19000:
        raise ValueError("port must be between 1024 and 19000")
    new = {"host": HOST, "port": int(port), "data_dir": "data", "home_dir": "home", "tools": "core",
           "llm_provider": None, "embeddings": "off", "capture_hooks": False}
    if old != new:
        (md / "config.json").write_text(json.dumps(new, indent=2) + "\n", encoding="utf-8")
    mcp = claude and _merge_mcp(target / ".mcp.json", mcp_entry(root, target, new["port"]))
    gi = _merge_gitignore(target / ".gitignore")
    return {"port": new["port"], "mcp_changed": mcp, "gitignore_changed": gi, "config_changed": old != new}


def configure_codex(root, target):
    target = Path(target).resolve()
    path = target / ".codex" / "config.toml"
    if not path.resolve().is_relative_to(target):
        raise ValueError("Codex config must be inside the project")
    current = path.read_text(encoding="utf-8") if path.exists() else ""
    entry = {"command": sys.executable,
             "args": [str(Path(__file__).resolve()), str(Path(root).resolve()), str(target)]}
    servers = tomllib.loads(current).get("mcp_servers", {})
    if SERVER_NAME in servers and servers[SERVER_NAME] != entry:
        raise ValueError("Existing Codex agentmemory configuration requires manual reconciliation")
    result = configure(root, target, claude=False)
    if SERVER_NAME not in servers:
        block = (f"\n[mcp_servers.{SERVER_NAME}]\ncommand = {json.dumps(entry['command'])}\n"
                 f"args = {json.dumps(entry['args'])}\n")
        updated = current.rstrip("\r\n") + "\n" + block
        tomllib.loads(updated)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(updated, encoding="utf-8")
    return {**result, "codex_changed": SERVER_NAME not in servers}


def run_mcp(root, target):
    cfg = read_config(target)
    if not cfg or not _compose_state(target, cfg["port"]) or not health(cfg["port"]):
        raise SystemExit("Start the project Agent Memory service before opening Codex")
    env = service_env(target, cfg)
    env["AGENTMEMORY_FORCE_PROXY"] = "1"
    env["AGENTMEMORY_DATA_DIR"] = str(mem_dir(target) / "data" / INSTANCE_DIR)
    cmd = ["node", str(checkout(root) / "dist" / "cli.mjs"), "mcp"]
    return subprocess.run(cmd, env=env, cwd=mem_dir(target)).returncode


# ---- service management ----
def _pid_alive(pid):
    if not isinstance(pid, int) or pid <= 0:
        return False
    if os.name == "nt":
        out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout
        return str(pid) in out.split()
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def health(port, timeout=2):
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(f"http://{HOST}:{port}/agentmemory/livez", timeout=timeout) as r:
            return r.status == 200
    except (OSError, ValueError):
        return False


def listener_pids(port, run=subprocess.run):
    """PIDs listening on the REST, viewer and engine ports (the CLI daemonizes, so the launcher pid is not enough)."""
    ports = {port, port + 2, port + 46023}
    found = set()
    try:
        if os.name == "nt":
            out = run(["netstat", "-ano", "-p", "tcp"], capture_output=True, text=True).stdout
            for line in out.splitlines():
                f = line.split()
                if len(f) >= 5 and f[3] == "LISTENING" and f[1].startswith(HOST + ":") and f[1].rsplit(":", 1)[1].isdigit()                         and int(f[1].rsplit(":", 1)[1]) in ports and f[4].isdigit():
                    found.add(int(f[4]))
        else:
            for p in ports:
                out = run(["lsof", "-t", f"-iTCP@{HOST}:{p}", "-sTCP:LISTEN"], capture_output=True, text=True).stdout
                found.update(int(x) for x in out.split() if x.isdigit())
    except OSError:
        pass
    return sorted(found)


def _read_pids(target):
    try:
        d = json.loads((mem_dir(target) / "memory.pid").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(d, dict):
        return []
    pids = d.get("pids") or [d.get("pid")]
    return [x for x in pids if type(x) is int and x > 0] if isinstance(pids, list) else []


def status(target, alive=_pid_alive, probe=health):
    cfg = read_config(target)
    if not cfg:
        return {"state": "unconfigured", "port": None, "pid": None}
    pids = _read_pids(target)
    pid = pids[0] if pids else None
    up = probe(cfg["port"])
    if _compose_state(target, cfg["port"]) and up:
        state = "running"
    elif any(alive(x) for x in pids):
        state = "running" if up else "starting-or-unhealthy"
    else:
        state = "running-untracked" if up else ("stale-pid" if pid is not None else "stopped")
    return {"state": state, "port": cfg["port"], "pid": pid, "pids": pids, "healthy": up, "url": f"http://{HOST}:{cfg['port']}"}


def service_env(target, cfg, environ=None):
    source = os.environ if environ is None else environ
    env = {k: v for k, v in source.items() if k.upper() in SYSTEM_ENV}
    md = mem_dir(target)
    home = str(md / "home")
    env.update({"USERPROFILE": home, "HOME": home, "AGENTMEMORY_DATA_DIR": str(md / "data"),
                "AGENTMEMORY_ENV_FILE": str(md / "home" / ".env"), "AGENTMEMORY_TOOLS": "core",
                "AGENTMEMORY_AUTO_COMPRESS": "false", "AGENTMEMORY_INJECT_CONTEXT": "false",
                "III_TELEMETRY_ENABLED": "false",
                "AGENTMEMORY_URL": f"http://{HOST}:{cfg['port']}"})
    return env


def start(root, target, popen=subprocess.Popen, wait=60, sleep=time.sleep):
    cfg = read_config(target)
    if not cfg:
        raise ValueError("memory not configured; run bootstrap/update or `memory configure`")
    if (mem_dir(target) / "home" / ".agentmemory" / "engine-state.json").exists():
        raise RuntimeError("Legacy Agent Memory runtime state requires manual reconciliation")
    st = status(target)
    if st["state"] in ("running", "running-untracked"):
        return {**st, "action": "already-running"}
    if not _port_free(cfg["port"]):
        raise RuntimeError("Agent Memory port is occupied")
    cli = checkout(root) / "dist" / "cli.mjs"
    node = shutil.which("node")
    if not cli.is_file() or not node:
        raise RuntimeError(f"missing {'node' if not node else cli}; build with: "
                           "cd external/agentmemory && npm install --ignore-scripts && npm run build")
    md = mem_dir(target)
    cmd = [node, str(cli), "--instance", INSTANCE, "--port", str(cfg["port"]), "--data-dir", str(md / "data"), "--tools", "core"]
    kw = {"cwd": str(md), "env": service_env(target, cfg), "stdin": subprocess.DEVNULL}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    else:
        kw["start_new_session"] = True
    with open(md / "memory.log", "ab") as log:
        proc = popen(cmd, stdout=log, stderr=log, **kw)
    (md / "memory.pid").write_text(json.dumps({"pid": proc.pid, "port": cfg["port"], "started": time.time()}),
                                   encoding="utf-8")
    for _ in range(wait):
        if _compose_state(target, cfg["port"]) and health(cfg["port"]):
            pids = sorted({proc.pid, *listener_pids(cfg["port"])})
            (md / "memory.pid").write_text(json.dumps({"pid": proc.pid, "pids": pids, "port": cfg["port"]}),
                                           encoding="utf-8")
            return {**status(target), "action": "started"}
        sleep(1)
    return {**status(target), "action": "started-not-healthy-yet"}


def _compose_state(target, port):
    data = mem_dir(target) / "data" / INSTANCE_DIR
    try:
        state = json.loads((data / "engine-state.json").read_text(encoding="utf-8"))
        if (data.resolve() == data
                and (data / "engine-state.json").resolve() == data / "engine-state.json"
                and state["kind"] == "compose" and state["restPort"] == port
                and state["namespace"] == f"agentmemory-{port}"
                and type(state["composePid"]) is int and state["composePid"] > 0
                and Path(state["file"]).resolve() == data / "compose" / "worker-compose.yaml"
                and Path(state["stateDir"]).resolve() == data / "compose-state"
                and state["engineUrl"] == f"ws://{HOST}:{port + 46023}"):
            return True
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return False


def stop(root, target, run=subprocess.run):
    cfg = read_config(target)
    if not cfg:
        return status(target)
    md = mem_dir(target)
    port = cfg["port"]
    state_path = md / "data" / INSTANCE_DIR / "engine-state.json"
    legacy_path = md / "home" / ".agentmemory" / "engine-state.json"
    if not _compose_state(target, port):
        if state_path.exists() or legacy_path.exists() or not _port_free(port):
            return {**status(target), "action": "stop-refused-unverified"}
    else:
        cli = checkout(root) / "dist" / "cli.mjs"
        node = shutil.which("node")
        if not node or not cli.is_file():
            raise RuntimeError("Agent Memory CLI is unavailable")
        cmd = [node, str(cli), "stop", "--instance", INSTANCE, "--port", str(port), "--data-dir", str(md / "data")]
        result = run(cmd, env=service_env(target, cfg), cwd=str(md), capture_output=True, timeout=90,
                     stdin=subprocess.DEVNULL)
        if result.returncode != 0 or state_path.exists() or not _port_free(port):
            return {**status(target), "action": "stop-incomplete"}
    (md / "memory.pid").unlink(missing_ok=True)
    return status(target)


def recover(root, target, **kw):
    """Remove obsolete local locks and restart only after a verified stop."""
    stopped = stop(root, target)
    if stopped["state"] != "stopped" or "action" in stopped:
        return stopped
    md = mem_dir(target)
    removed = []
    for name in ("memory.pid", f"data/{INSTANCE_DIR}/compose/worker-compose.lock", "data/compose/worker-compose.lock", "data/.lock", "data/lock", "data/LOCK"):
        p = md / name
        if p.is_file():
            p.unlink()
            removed.append(name)
    return {**start(root, target, **kw), "removed": removed}


def run(root, target, action):
    if action == "configure-codex":
        return configure_codex(root, target)
    if action == "configure":
        return configure(root, target)
    if action == "status":
        return status(target)
    if action == "start":
        return start(root, target)
    if action == "stop":
        return stop(root, target)
    if action == "recover":
        return recover(root, target)
    raise ValueError(f"unknown action {action}")


if __name__ == "__main__":
    raise SystemExit(run_mcp(Path(sys.argv[1]), Path(sys.argv[2])))
