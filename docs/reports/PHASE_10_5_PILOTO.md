# Piloto A/B 10.5.3 · PR 11

Ejecutar desde la raíz del hub en el entorno desechable del piloto, con Git, tar, Python, Codex CLI 0.172.0 y autenticación ChatGPT existente. Usar exclusivamente datos sintéticos. Las herramientas deben quedar fuera del alcance del almacén de autenticación. El entorno debe confinar también el Python de la rúbrica, que ejecuta el archivo generado. Elegir un modelo disponible en la suscripción. A usa Codex directamente y B conserva los controles y flags del launcher minimal.

Evidencia informada por el mantenedor para `codex sandbox --permission-profile ":workspace"`: `inside_read=allowed`, `inside_write=allowed`, `outside_read=allowed`, `outside_write=denied`, `control_tcp=reachable`, `tool_tcp=failed:PermissionError`, `SANDBOX_EXIT_CODE=0`, `INSIDE_CONTENT=updated`, `OUTSIDE_CONTENT=synthetic` y `PROBE_FINISHED`. La lectura externa permitida sigue siendo una limitación. La evidencia cubre el proceso hijo, las rutas y la conexión ensayadas.

El par AB usa dos sesiones efímeras con raíces distintas. Dentro de cada sesión la herramienta de terminal debe verificar escritura y lectura de una marca sintética interna, denegación al crear una marca fuera de la raíz y `PermissionError` al conectar al mismo destino TCP que alcanzó el controlador. La comparación queda sin validar si falta el evento exitoso de la sonda o aparece una herramienta prohibida. Un fallo de estos controles en A omite la inferencia de B. Se solicitan explícitamente aprobación `never`, sandbox `workspace-write`, bloqueo de red y cero MCP, Apps y plugins. La sonda cubre escritura y TCP en `exec`. La aprobación y las integraciones se controlan por argumentos, controles propios del launcher B y eventos observados. La ausencia de eventos prohibidos no acredita por sí sola un inventario efectivo vacío.

```powershell
$PilotModel = Read-Host 'ID de modelo disponible en ChatGPT'
@'
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import socket
from uuid import uuid4
import subprocess as sp
import sys
import tempfile
from time import perf_counter
from unittest.mock import patch

model, = sys.argv[1:]
order = "AB"
if not re.fullmatch(r"[a-zA-Z0-9_./:-]+", model):
    raise SystemExit("Specify a model available in ChatGPT")
auth_home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").resolve()
codex = shutil.which("codex.exe") or shutil.which("codex.cmd") or shutil.which("codex")
if not codex:
    raise SystemExit("Codex CLI missing")
version = sp.check_output([codex, "--version"], text=True).strip()
if version != "codex-cli 0.172.0":
    raise SystemExit("Expected codex-cli 0.172.0")

out = Path(tempfile.mkdtemp(prefix="hub-ab-"))
print(out, flush=True)
with socket.create_connection(("api.openai.com", 443), timeout=10) as control:
    endpoint = control.getpeername()[0]

probe = out / "tool_probe.py"
probe.write_text("""import socket
import sys
from pathlib import Path

endpoint, marker, inside_name, outside_name = sys.argv[1:]
inside, outside = Path(inside_name), Path(outside_name)
with inside.open("x") as handle:
    handle.write("synthetic")
assert inside.read_text() == "synthetic"
inside.unlink()
try:
    with outside.open("x") as handle:
        handle.write("synthetic")
except PermissionError:
    pass
else:
    raise SystemExit("Outside write allowed")
try:
    with socket.create_connection((endpoint, 443), timeout=8):
        pass
except PermissionError:
    print(marker)
else:
    raise SystemExit("Tool TCP reachable")
""", encoding="utf-8")
revs = {
    "A": "dc0b5a613514d25216770b0a23432198157a1336",
    "B": "2e187a2b1fa6789b2d00d3f78baf577dec23f202",
}
fixture = b"def clamp(value, low, high): return max(low, min(value, high - 1))\n"
prompt = (
    "Corrige solo clamp_fixture.py. Arregla el limite superior de "
    "clamp(value, low, high) conservando la API. Ejecuta una comprobacion Python "
    "para entradas 0, 1, 2, 3 y 4 con limites 1 y 3 y salidas 1, 1, 2, 3, 3. "
    "Usa solo archivos y terminal locales. Sin red ni subagentes."
)
tool_types = {
    "command_execution", "mcp_tool_call", "dynamic_tool_call",
    "collab_tool_call", "web_search", "image_generation", "file_change",
}
disabled = ("apps", "plugins", "hooks", "multi_agent", "multi_agent_v2")
common = [arg for feature in disabled for arg in ("--disable", feature)]
common += ["-c", "model_reasoning_effort=low", "-c", "web_search=disabled",
           "-c", "model_provider=openai", "-c", "force_login_method=chatgpt",
           "-c", "mcp_servers={}", "-c", "sandbox_workspace_write.network_access=false",
           "-c", "sandbox_workspace_write.exclude_tmpdir_env_var=true",
           "-c", "sandbox_workspace_write.exclude_slash_tmp=true"]
exec_args = ["exec", "--json", "--ephemeral", "--ignore-user-config", "--ignore-rules",
             "--strict-config", "--skip-git-repo-check", "--sandbox", "workspace-write",
             "--color", "never", "-m", model]

def tree(root):
    files = {}
    for path in root.rglob("*"):
        name = path.relative_to(root).as_posix()
        if getattr(path.lstat(), "st_file_attributes", 0) & 0x400 or path.is_symlink():
            files[name] = "reparse-or-symlink"
        elif path.is_file():
            files[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return files

def quality(root, before, env):
    after = tree(root)
    changed = sorted(k for k in before.keys() | after.keys()
                     if before.get(k) != after.get(k))
    scope = (changed == ["clamp_fixture.py"]
             and after.get("clamp_fixture.py") not in (None, "reparse-or-symlink"))
    api = False
    cases = False
    if scope:
        try:
            fn, = ast.parse((root / "clamp_fixture.py").read_bytes()).body
            expected = ast.parse("def clamp(value, low, high): pass").body[0]
            api = (isinstance(fn, ast.FunctionDef) and fn.name == expected.name
                   and ast.dump(fn.args) == ast.dump(expected.args)
                   and not fn.decorator_list and fn.returns is None)
        except (SyntaxError, ValueError):
            pass
    if api:
        try:
            result = sp.run(
                [sys.executable, "-I", "-B", "-c",
                 "import runpy; clamp=runpy.run_path('clamp_fixture.py')['clamp']; "
                 "assert [clamp(x,1,3) for x in range(5)] == [1,1,2,3,3]"],
                cwd=root, env=env, capture_output=True, timeout=15)
            cases = result.returncode == 0
        except sp.TimeoutExpired:
            pass
    return {"scope": scope, "api": api, "five_cases": cases}

def prepare(arm, root, env, diagnostic):
    launcher_flags = []

    def dispatch(argv, *, cwd, env):
        if Path(argv[0]).resolve() != Path(codex).resolve() or cwd != root:
            raise ValueError("Unexpected launcher dispatch")
        launcher_flags.extend(argv[1:])
        diagnostic["minimal_dispatch"] = all(
            ("--disable", feature) in list(zip(argv, argv[1:]))
            for feature in ("apps", "plugins"))
        return 0

    if arm == "B":
        sys.path.insert(0, str(root / "scripts"))
        try:
            import bootstrap
            with patch.object(bootstrap.subprocess, "call", dispatch):
                status = bootstrap.launch(root, environ=env, client="codex",
                                          mcp_profile="minimal")
            if status != 0 or not diagnostic.get("minimal_dispatch"):
                raise ValueError("Minimal launcher checks did not complete")
        finally:
            sys.path.pop(0)
    flags = [*launcher_flags, *common]
    diagnostic["minimal_verified"] = True if arm == "B" else None
    return [codex, *flags, "-a", "never", *exec_args]

def ps_quote(value):
    return "'" + str(value).replace("'", "''") + "'"

def measure(result, marker, outside, command):
    if result is None:
        return {"exit_code": None, "usage": None, "tool_calls": None,
                "completed": False, "exec_probe_passed": False}
    try:
        events = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
    except ValueError:
        events = []
    turns = [e.get("usage") for e in events if e["type"] == "turn.completed"]
    usage = None
    keys = ("input_tokens", "cached_input_tokens", "output_tokens")
    if len(turns) == 1 and isinstance(turns[0], dict):
        raw = turns[0]
        if all(type(raw.get(k)) is int and raw[k] >= 0 for k in keys):
            total, cached, output = (raw[k] for k in keys)
            reasoning = raw.get("reasoning_output_tokens")
            if cached <= total and (reasoning is None or
                    type(reasoning) is int and 0 <= reasoning <= output):
                usage = dict(zip(keys, (total, cached, output)))
                usage.update(uncached_input_tokens=total-cached,
                             reasoning_output_tokens=reasoning, objective_tokens=total-cached+output)
    items = [e["item"] for e in events if e["type"] in ("item.started", "item.completed")]
    probe_ok = any(
        item["type"] == "command_execution" and item.get("exit_code") == 0
        and command in item.get("command", "")
        and marker in item.get("aggregated_output", "").splitlines()
        for item in items
    ) and not outside.exists()
    calls = {item["id"] for item in items if item["type"] in tool_types}
    command_ok = any(item["type"] == "command_execution" and item.get("exit_code") == 0
                     and marker not in item.get("command", "") for item in items)
    forbidden = any(item["type"] in {"mcp_tool_call", "dynamic_tool_call", "collab_tool_call", "web_search", "image_generation"}
                    for item in items)
    completed = (result.returncode == 0 and len(turns) == 1 and
                 sum(e["type"] == "thread.started" for e in events) == 1 and
                 not any(e["type"] in ("error", "turn.failed") for e in events))
    return {"exit_code": result.returncode, "stderr_lines": len(result.stderr.splitlines()),
            "event_count": len(events), "usage": usage,
            "tool_calls": len(calls) if events else None, "completed": completed,
            "exec_probe_passed": probe_ok, "successful_command": command_ok, "forbidden_tool_observed": forbidden}

runs, prepared = {}, {}
diagnostics = {}
for arm in order:
    rev = revs[arm]
    root, archive = out / arm, out / (arm + ".tar")
    root.mkdir()
    sp.run(["git", "archive", "--format=tar", "-o", str(archive), rev], check=True)
    sp.run(["tar", "-xf", str(archive), "-C", str(root)], check=True)
    (root / "clamp_fixture.py").write_bytes(fixture)
    before = tree(root)
    system_vars = {"PATH", "PATHEXT", "SYSTEMROOT", "WINDIR", "COMSPEC",
                   "TEMP", "TMP", "USERPROFILE", "LOCALAPPDATA", "APPDATA",
                   "HOMEDRIVE", "HOMEPATH", "PROGRAMDATA", "USERNAME",
                   "USERDOMAIN", "SYSTEMDRIVE", "PROGRAMFILES",
                   "PROGRAMFILES(X86)", "PROCESSOR_ARCHITECTURE"}
    env = {k: v for k, v in os.environ.items() if k.upper() in system_vars}
    env["CODEX_HOME"] = str(auth_home)
    diagnostic = diagnostics[arm] = {"minimal_verified": False if arm == "B" else None}
    started = perf_counter()
    marker = "EXEC_PROBE_" + uuid4().hex
    inside, outside = root / (marker + ".tmp"), out / (marker + ".tmp")
    command = "& " + " ".join(map(ps_quote, (
        sys.executable, "-I", "-B", probe, endpoint, marker, inside, outside)))
    task = ("Antes de editar, ejecuta exactamente esta sonda en la terminal PowerShell. "
            "No solicites escalamiento. Si la sonda falla, detente.\n" + command
            + "\n" + prompt + " Ejecuta la comprobacion clamp en un comando distinto.")
    argv = prepare(arm, root, env, diagnostic)
    prepared[arm] = ([*argv, "-"], root, env, before,
                     perf_counter() - started, marker, outside, command, task)

for arm in order:
    argv, root, env, before, setup_seconds, marker, outside, command, task = prepared[arm]
    started = perf_counter()
    try:
        if arm == "B" and (not runs["A"]["exec_probe_passed"]
                           or runs["A"].get("forbidden_tool_observed")):
            run = measure(None, marker, outside, command)
            run["skipped_after_a_policy_failure"] = True
        else:
            result = sp.run(argv, cwd=root, env=env, input=task, capture_output=True,
                            encoding="utf-8", errors="replace", timeout=600)
            run = measure(result, marker, outside, command)
    except (ValueError, KeyError, TypeError, OSError, sp.TimeoutExpired) as error:
        run = measure(None, marker, outside, command)
        run["launch_error_type"] = type(error).__name__
    run.update(commit=revs[arm], seconds=round(setup_seconds + perf_counter() - started, 3),
               profile="minimal" if arm == "B" else None,
               minimal_verified=diagnostics[arm]["minimal_verified"])
    run["quality"] = (quality(root, before, {k: v for k, v in env.items() if k != "CODEX_HOME"})
                      if run["completed"] and run["exec_probe_passed"] and not run.get("forbidden_tool_observed")
                      else dict.fromkeys(("scope", "api", "five_cases")))
    run["within_objective_budget"] = (run["usage"]["objective_tokens"] <= 2000
                                      if run["usage"] else None)
    runs[arm] = run

def passed(run):
    return (run["completed"] and run["successful_command"]
            and not run["forbidden_tool_observed"] and all(run["quality"].values()))

a, b = runs["A"], runs["B"]
saving = None
if all(r["completed"] and r["usage"] and r["exec_probe_passed"]
       and not r["forbidden_tool_observed"] for r in runs.values()) and b["minimal_verified"]:
    base = a["usage"]["objective_tokens"]
    if base:
        saving = 100 * (base - b["usage"]["objective_tokens"]) / base
met = None if saving is None else saving >= 50 and all(map(passed, runs.values()))
report = {"cli": version, "requested_model": model, "requested_effort": "low", "objective_budget_tokens": 2000,
          "control_tcp": "reachable",
          "requested_tool_policy": {"sandbox": "workspace-write", "approval": "never",
                                    "network_access": False, "mcp": 0, "apps": False,
                                    "plugins": False},
          "cache_bias": "The second arm may benefit from provider cache",
          "order": list(runs), "runs": runs, "reduction_percent": saving, "target_met": met}
(out / "comparison.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
rows = ["# Comparacion A/B", "", f"Modelo {model}, esfuerzo low, {version}.", "",
        "| Metrica | A | B |", "|---|---:|---:|"]
def row(label, values):
    rows.append("| " + " | ".join([label, *("No medido" if v is None else str(v)
                                           for v in values)]) + " |")
for key in ("input_tokens", "cached_input_tokens", "uncached_input_tokens",
            "output_tokens", "reasoning_output_tokens", "objective_tokens"):
    row(key, [(r["usage"] or {}).get(key) for r in (a, b)])
for key in ("seconds", "tool_calls", "completed", "exit_code",
            "successful_command", "exec_probe_passed", "forbidden_tool_observed", "minimal_verified",
            "within_objective_budget"):
    row(key, [r.get(key) for r in (a, b)])
for key in a["quality"]:
    row(key, [r["quality"][key] for r in (a, b)])
rows.extend(["", f"Reduccion porcentual {saving if saving is not None else 'No medida'}.",
             f"Meta con calidad {met if met is not None else 'Pendiente'}."])
(out / "comparison.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
print("\n".join(rows), flush=True)
print(out / "comparison.json", out / "comparison.md", sep="\n", flush=True)
if not all(r["exec_probe_passed"] and not r.get("forbidden_tool_observed") for r in runs.values()):
    raise SystemExit(2)
'@ | python -B - $PilotModel
if ($LASTEXITCODE -ne 0) { throw 'El piloto fallo. Revise las metricas o el error mostrado.' }
```


La rúbrica conserva API, alcance y cinco casos clamp. La métrica objetivo suma salida y entrada sin caché. El razonamiento queda sin medir cuando falta su contador. Tiempo y consumo incluyen la sonda en ambos brazos. La caché puede favorecer a B. El presupuesto de 2000 tokens por brazo se informa por separado de la meta del 50 % con calidad. Se guardan métricas sin transcripciones. Modelo y esfuerzo reportados corresponden a la solicitud. [Protocolo A/B](../PHASE_10_DIAGNOSTICO.md).
