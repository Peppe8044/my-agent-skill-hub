# Bitácora de trabajo del hub

| Fecha (UTC) | Tarea | Cambios y justificación | Validación / evidencia | Riesgos / siguiente paso |
|---|---|---|---|---|
| 2026-11-08 | HUB-001 | Creación de biblioteca de agentes y skills portables, selección de stack por proyecto, documentación obligatoria y CI | Configuración inicial y validación por CLI/CI prevista; verificar ejecución de workflow tras publicar | Aún no hay motor autónomo multiagente ni protecciones de rama activadas |
| 2026-11-26 | HUB-002 | Agrega agente `orchestrator` (sesión principal, `model: opus`) que decide y delega; asigna modelo por rol: opus a supervisor/solution-architect/security-reviewer, sonnet a ejecutores y revisores (antes todos `inherit`) | `python scripts/hub.py validate` y `python -m unittest discover -s tests -v` (ver commit) | Validar en un proyecto real que `claude --agent orchestrator` delega con el ruteo esperado |
| 2026-11-26 | HUB-003 | Skills obligatorias por agente vía campo `skills` (preload documentado de Claude Code), contrato `### Run report` (modelo, skills, tiempos, comandos), reglas de delegación del orquestador y plantilla `AGENT_RUNS.md`. Origen: en un proyecto real los subagentes no aplicaron skills porque las definiciones solo decían "consult relevant skills" y el orquestador no las nombró en los encargos | `python scripts/hub.py validate` -> PASS; `python -m unittest discover -s tests` -> 9 OK (incluye 2 pruebas nuevas del validador) | Verificar en la próxima ejecución real que cada entrega trae el Run report; la duración/tokens solo existen si el runtime los expone |
| 2026-11-27 | HUB-004 | Ruteo de modelos: solo orchestrator en opus, resto en sonnet; skills deben invocarse con Skill; qa-engineer no reemplazable por otro revisor. Pedido del usuario tras detectar solution-architect en opus en Support Hub/Arcana | `python scripts/hub.py validate` PASS; `python -m unittest` OK | Sincronizar agentes en Support Hub y en `~/.claude/agents` |


## Plantilla para nuevos registros
```md
### YYYY-MM-DD — ID — Título
- Objetivo:
- Decisión y por qué:
- Archivos afectados:
- Comandos/pruebas realmente ejecutados y resultado:
- Revisión de seguridad y documentación:
- Bloqueos, riesgos y próximas acciones:
- Responsable/aprobación:
```

## 2026-11-27 — HUB-004
Added 15 game specialists and 24 original portable skills. Runtime tests pending; external packages not installed. Review CI before merge.

## 2026-11-27 — HUB-005
Added eight upstream repositories as pinned Git submodules under external/. No upstream hooks, packages or MCP servers activated. Git checkout and runtime verification pending.

## 2026-11-27 — HUB-006
Project installer and automatic new-project bootstrap; external discovery only, no automatic activation. Tests added; runtime/CI results pending.

## 2026-11-27 — HUB-007
Added central external skill approval/copy mechanism, default remote MCP definitions, integration status command and local service setup guidance. No upstream skills approved or services executed yet. Tests added; execution pending.

## 2026-11-27 — HUB-008
Added bootstrap, local report, managed-file verification, explicit Opus launcher and tests. Previous CI run 46030114336 completed successfully. New CI and actual runtime checks pending.

## 2026-11-27 — Nota de fusión (HUB-004 duplicado)
El identificador HUB-004 se asignó en paralelo en `main` (ruteo de modelos, fila de la tabla superior) y en esta rama (especialistas de juego, sección anterior). Ambos registros se conservan sin cambios; las referencias posteriores usan `HUB-004/main` y `HUB-004/feat`.

### 2026-11-28 — HUB-009 — Fase 2: conflictos del PR #2, política de modelos verificada en runtime, instalador y doctor
- Objetivo: resolver los conflictos del PR #2 con `main` sin perder mejoras; corregir todos los hallazgos de la auditoría de fase 1 (política de modelos, instalador, doctor); verificar el ruteo con delegaciones reales.
- Decisión y por qué:
  - Merge (no rebase) de `origin/main` para no forzar el push.
  - Política final del owner: Opus solo orquestador, Sonnet ejecución especializada, Haiku tareas simples, sin escalada (ADR 0003).
  - `CLAUDE_CODE_SUBAGENT_MODEL=sonnet` se **conserva**. La prueba real en Claude Code 2.1.332 mostró que solo actúa como respaldo de subagentes sin modelo y no anula el frontmatter. El hallazgo alto de la fase 1 era incorrecto para este runtime.
  - Se añade el hook propio `model_guard`, que es la única defensa ante un `model: opus` explícito.
  - El instalador mantiene `full` por defecto, con detección de MCP duplicados y preservación de archivos del proyecto (ADR 0004).
- Archivos afectados:
  - Merge `da57564`: orchestrator.md, CHANGELOG.md y WORK_LOG.md.
  - `f6c37f8`: scripts/{model_policy,doctor}.py (nuevos), hub.py, bootstrap.py, project_install.py, .claude/hooks/model_guard.py, .claude/settings.json, MODEL_POLICY.json y tests/.
  - `aef24f4`: AGENTS.md, CLAUDE.md, README.md, agents/, .claude/agents/{orchestrator,supervisor}.md, skill token-budget (3 copias), templates/project/AGENT_RUNS.md, docs/ y ADR 0003/0004.
  - Este registro: docs/MODEL_ROUTING_REPORT.md, docs/QUALITY_REPORT.md, CHANGELOG.md, endurecimiento y mensaje del hook.
- Comandos/pruebas realmente ejecutados y resultado:
  - `python scripts/hub.py validate`: PASS.
  - `python scripts/hub.py doctor`: exit 0, con 11 OK y 2 WARN (`core.longpaths`, repositorio dentro de OneDrive).
  - `python -m unittest discover -s tests -v`: 57 tests OK (170,5 s).
  - `git submodule status`: 8 submódulos en los commits fijados.
  - Commits verificados por separado en worktrees limpios: `f6c37f8` y `aef24f4`, ambos con validate PASS y 57 tests OK.
  - Pruebas reales de delegación `claude -p --agent orchestrator --model opus` antes, de control y después: ver docs/MODEL_ROUTING_REPORT.md. Costo total 1,0461 USD.
- Revisión de seguridad y documentación:
  - Revisado por el orquestador:
    - El hook falla de forma cerrada y no puede ampliarse a Opus desde MODEL_POLICY.json.
    - Ningún `subprocess` usa `shell=True`.
    - El instalador no imprime secretos de `~/.claude.json` (solo nombres y URLs normalizadas).
    - `doctor` nunca invoca el CLI de Ollama, que arranca la app de escritorio.
  - Documentación alineada en el commit `aef24f4`.
- Bloqueos, riesgos y próximas acciones:
  - Resultado del CI tras el push: ver el PR #2.
  - Hallazgo de la fase 1 pendiente: indie-game-studio aún no tiene la política instalada. Depende de fusionar el PR y de instalar MCP (restricción vigente).
  - Repositorios bajo una ruta de OneDrive: el proceso no está activo, pero hay riesgo si se reanuda la sincronización.
  - `core.longpaths` no está activado.
  - Repetir MODEL_ROUTING_REPORT al actualizar Claude Code.
- Responsable/aprobación: owner (Peppe8044) aprobó la fase 2 y la política; ejecución delegada por el orquestador Opus a ejecutores Sonnet/Haiku; merge del PR pendiente de autorización.

### 2026-11-28 — HUB-010 — Fase 3: integración de capacidades externas y control de tokens
- **Objetivo:**
  - Inventariar y clasificar de forma determinista los 8 submódulos.
  - Incorporar de forma automática las capacidades aprobadas, con carga bajo demanda, procedencia y rollback.
  - Incorporar las reglas de control de tokens a la configuración reutilizable.
- **Decisión y por qué (ADR 0005):**
  - Aprobación por reglas: licencia permitida; solo la copia canónica; las capacidades propias ganan en los duplicados; sin código y con revisión si la skill depende de scripts; solo seguridad defensiva; sin patrones inseguros; agentes solo Sonnet o Haiku.
  - Dos niveles:
    - 14 skills activas detectadas de forma nativa.
    - Catálogo bajo demanda con 981 skills y 45 agentes, accesible mediante `skill-catalog` y `.agent-hub/bin/catalog.py`.
    - Motivo: instalar cientos de skills activas añadiría sus descripciones al contexto de cada sesión.
  - Ajustes del orquestador sobre el escáner:
    - R6b: un nombre con intención defensiva anula los falsos positivos (10 recuperadas).
    - R9b: dominio por defecto según el repositorio.
    - Exclusión del nivel activo de las herramientas de ECC y de otros harnesses de orquestación.
  - `launch` pasa `--effort` porque la configuración global `xhigh` prevalecía sobre el frontmatter (evidencia en TOKEN_USAGE_REPORT).
- **Archivos afectados:**
  - Código y pruebas: `scripts/external_scan.py` (nuevo), `scripts/smoke_bootstrap.py` (nuevo), `templates/agent-hub/catalog.py` (nuevo), project_install, integrations, hub, bootstrap, doctor, model_policy, `model_guard`, `MODEL_POLICY.json` y tests (3 archivos nuevos).
  - Agentes y skills: `.claude/agents/*` (effort), skill `skill-catalog` y `token-budget`.
  - Registros: `registry/` (inventario, capacidades aprobadas y skills).
  - Documentación: `docs/` (3 informes generados, ADR 0005, TOKEN_USAGE_REPORT, QUALITY_REPORT), README, AGENTS.md y CLAUDE.md.
- **Comandos/pruebas realmente ejecutados y resultado:**
  - `python -m unittest discover -s tests`: 93 OK.
  - `python scripts/external_scan.py --check`: OK.
  - `python scripts/smoke_bootstrap.py <temp>`: `ok: true`.
  - Prueba real `claude -p` en el proyecto temporal: detección de 57 skills, carga bajo demanda, Opus y `xhigh` bloqueados.
  - `--effort high` verificado en la transcripción.
  - Proyecto temporal eliminado al terminar.
- **Revisión de seguridad y documentación:**
  - Sin ejecución de código externo; hooks, MCP y servicios solo en el inventario.
  - Validación de rutas en el instalador y en `catalog.py`.
  - Licencias copiadas; AGPL y repositorios sin licencia no se redistribuyen.
  - Ver QUALITY_REPORT.
- **Bloqueos, riesgos y próximas acciones:**
  - Revisión humana pendiente de 181 skills con scripts y de los 45 agentes del catálogo.
  - Sigue la configuración global `effortLevel=xhigh` (decisión del owner).
  - Agent Memory, OpenViking y los hooks de ECC siguen sin instalar (restricción vigente).
  - La instalación completa tarda alrededor de 1 minuto por los hashes y el `git status` de cada repositorio.
- **Responsable/aprobación:**
  - El owner (Peppe8044) autorizó la fase 3 y la fusión del PR #2.
  - Ejecutores: S1 Sonnet, S2 Sonnet y S3 Haiku, todos con `effort: medium`.
  - La fusión del nuevo PR está pendiente.

### 2026-11-28 — HUB-011 — Fase 4: ECC selectivo, gestor de hooks, presupuesto de tokens e informes por fase
- **Objetivo:**
  - Cerrar la fase 3.
  - Integrar los hooks de ECC de forma selectiva con un gestor reutilizable.
  - Aplicar un control efectivo de tokens.
  - Implantar informes consolidados heredables.
- **Decisión y por qué:**
  - Se aprueba solo `pre:config-protection` de ECC, tras revisar su código.
  - Se usan guardas propias deterministas (`command_guard`, `file_guard`, `usage_tracker`) en lugar de hooks complejos o globales de ECC.
  - Los hooks de memoria, sesión y telemetría quedan solo en el inventario.
  - Presupuesto de tokens en `model_guard`, autorizado por el owner.
  - Hashes de contenido con LF normalizado.
  - Ver `docs/reports/PHASE_04_REPORT.md`.
- **Archivos afectados:**
  - Scripts: `hooks_manager.py` y `phase_report.py`.
  - Hooks propios en `.claude/hooks`.
  - Registros: `HOOK_REGISTRY.json` y `hook_decisions.json`.
  - Instalador, hub, doctor y `model_policy`.
  - Documentación: `docs/reports`, ECC_INTEGRATION_REPORT y HOOK_SECURITY_REPORT.
  - Reglas: AGENTS, CLAUDE, `documentation-ledger` y `documentation-keeper`.
- **Comandos/pruebas realmente ejecutados y resultado:**
  - Suite completa sin submódulos: 137 OK.
  - Prueba de humo end-to-end y comprobaciones de hooks en un proyecto temporal: todo correcto, rollback incluido.
  - Prueba real `claude -p`: 4 bloqueos de hooks y 1 delegación Haiku.
  - Proyecto temporal eliminado.
- **Revisión de seguridad y documentación:**
  - Ver HOOK_SECURITY_REPORT.
  - Sin cambios globales: el hash de la configuración de usuario no varió.
- **Bloqueos, riesgos y próximas acciones:**
  - CI final del PR #4.
  - La próxima fase debe iniciarse con `hub.py launch` en una sesión nueva.
  - Consumo de la fase: 239 699 tokens de ejecutores, por encima del objetivo.
- **Responsable/aprobación:**
  - El owner autorizó la fase 4 y el presupuesto de tokens.
  - Ejecutores: E1 Sonnet y E2 Haiku, con `effort: medium`.

### 2026-11-28 — HUB-012 — Fase 4.1: corrección del consumo de tokens y herencia obligatoria
- **Objetivo:**
  - Corregir los hallazgos de consumo confirmados (sin repetir la auditoría).
  - Incorporar las optimizaciones al núcleo reutilizable, para que todos los proyectos nuevos y existentes las hereden.
- **Decisión y por qué:**
  - El presupuesto pasa a ser técnico y persistente (`model_guard` y un libro por fase), ya que la skill por sí sola no limitaba el consumo.
  - Solo se delega en agentes del proyecto que precargan `token-budget`: los built-ins no pueden precargar skills.
  - `update` conserva únicamente las claves ajustables; las claves centrales siempre provienen del hub.
  - La fuente única de verdad es `MODEL_POLICY.json`.
  - Ver `docs/reports/PHASE_04_1_REPORT.md` y la sección "Herencia obligatoria" de GOVERNANCE.
- **Archivos afectados:**
  - Código: `model_guard`, instalador, bootstrap (`update`/`launch`), hub, `model_policy`, `hooks_manager`, `phase_report`, `catalog.py` y `external_scan`.
  - Configuración y registros: `MODEL_POLICY.json`, `settings.json`, `hook_decisions` y los registros regenerados.
  - Reglas y documentación: AGENTS, CLAUDE, GOVERNANCE, orquestador y supervisor, `token-budget`, protocolos y guías.
  - Pruebas: `test_inheritance` (nueva), `model_guard`, `hooks_manager`, `bootstrap`, `external_scan` y `phase_report`.
- **Comandos/pruebas realmente ejecutados y resultado:**
  - Pruebas focalizadas: correctas.
  - Prueba real de `claude -p` en un proyecto temporal actualizado con `update`:
    - Delegación a Haiku permitida, con `token-budget` cargada.
    - Segunda delegación bloqueada por el presupuesto de la sesión.
    - `general-purpose` bloqueado.
    - La sesión nueva quedó bloqueada por el presupuesto de la fase (23 876 tokens medidos).
  - Proyecto temporal eliminado.
  - Suite completa: ver el informe.
- **Revisión de seguridad y documentación:**
  - Sin cambios globales.
  - Los agentes externos no pueden ampliar modelos, concurrencia ni skills obligatorias.
- **Bloqueos, riesgos y próximas acciones:**
  - Un ejecutor ya en marcha puede superar el presupuesto, porque el hook solo actúa antes de delegar.
  - No existe un tope de tokens por subagente.
- **Responsable/aprobación:**
  - El owner autorizó la fase 4.1, el cambio de gobernanza y el requisito permanente.
  - Ejecutores de la fase en el hub: ninguno (0 tokens). La prueba real usó 23 876 tokens de Haiku.
- **Cierre (ajuste del owner):**
  - Se corrige la desviación del orquestador, que implementó directamente: unos 2,2 M tokens ponderados.
  - AGENTS, el orquestador y token-budget limitan su rol a coordinar. Solo puede ejecutar comandos deterministas cortos; Sonnet implementa.
  - Los informes separan el consumo del orquestador del de los ejecutores.
  - Pruebas focalizadas OK.
  - Fusión del PR #4 autorizada.

### 2026-11-28 — HUB-013 — Corrección del lanzador en el hub central
- **Problema:** `python scripts/hub.py launch --target . --phase 5` fallaba en el propio hub porque `verify_project` leía `.agent-hub/manifest.json`, que solo existe en proyectos instalados.
- **Cambio (`scripts/bootstrap.py`):**
  - `launch` distingue el hub central (`target == root`) y lo valida con `hub.validate` (nueva `verify_hub`). Los proyectos instalados mantienen `verify_project` y la validación del manifiesto.
  - Se comprueba el código de salida de `start-phase`; si falla, no se inicia Claude (código 4).
  - Sin manifiestos artificiales ni autoinstalación del hub.
- **Pruebas (`tests/test_bootstrap.py`):**
  - Hub central con `--phase`: no se crea manifiesto, `start-phase` se ejecuta antes de Claude y un fallo de `hub.validate` bloquea el lanzamiento.
  - Fallo de `start-phase`: Claude no se inicia.
  - Un proyecto sin manifiesto sigue fallando.
  - `python -m unittest tests.test_bootstrap` → Ran 7 tests, OK.
  - `python -m unittest discover -s tests` → Ran 154 tests, OK.
  - `python scripts/hub.py validate` → PASS.
- **Ejecución:** orchestrator (self), cambio de pocas líneas; ejecutores: ninguno (0 tokens). Riesgo bajo-medio (lanzador; sin cambios en hooks ni en la política): verificación por diff y pruebas focalizadas.

### 2026-11-28 — HUB-014 — Fase 5 (P5-T1): Agent Memory local y aislado por proyecto
- **Objetivo:** integrar `external/agentmemory` (commit 5c9e2e6) como componente reutilizable: sin APIs de pago, datos y puerto por proyecto, solo MCP, sin hooks de captura, sin cambios globales. ADR-0006.
- **Cambios:** `scripts/memory.py` (nuevo: configure/start/stop/status/recover), `scripts/hub.py` (subcomando `memory`), `scripts/bootstrap.py` (`bootstrap`/`update` llaman a `memory.configure`; `probe_memory` usa el puerto del proyecto), `tests/test_memory.py` (12 pruebas), `docs/decisions/0006-agent-memory.md`, `docs/CHANGELOG.md`. `project_install.py` e `integrations.py` sin cambios (la fusión de `.mcp.json` se hace en `memory.py`).
- **Dependencias:** `cd external/agentmemory && npm install --ignore-scripts && npm run build` (311 paquetes; `node_modules`/`dist` ignorados en el submódulo). El build modificó archivos rastreados de `plugin/scripts` en el submódulo (pendiente de restaurar; el sistema denegó `git checkout` automático).
- **Pruebas en vivo (2 proyectos temporales, Windows, Node 24):** (1) health OK en 127.0.0.1:3430 y :3530; (2) `remember` 201; (3) `smart-search` devuelve la decisión; (4) persiste tras stop/start; (5) el otro proyecto no la ve; (7) `bootstrap` dos veces: `.mcp.json` con una sola entrada `agentmemory` y otros servidores preservados, `.gitignore` con una línea, sin cambios en la segunda ejecución. `~/.agentmemory` no se creó.
- **Hallazgos:** el CLI se demoniza (el PID lanzado no sirve; se registran los PID que escuchan) y `agentmemory stop` oficial es necesario para reapar el demonio Compose; sin él el siguiente arranque falla ("Worker Compose daemon alive but REST not ready"). Corregido en `stop`/`recover`.
- **Verificación:** `python -m unittest tests.test_memory` → 12 OK; `python -m unittest discover -s tests` → Ran 166 tests, OK; `python scripts/hub.py validate` → PASS.
- **Seguridad:** solo loopback; claves de proveedores eliminadas del entorno del servicio; secreto en `data/secret` (ignorado por git), nunca en `.mcp.json`; sin hooks de captura. Riesgo residual: rutas absolutas en `.mcp.json`; descarga del motor `iii` en el primer arranque; comprobación MCP real con Claude Code pendiente (orquestador).
- **Responsable:** backend-engineer (sonnet). Consumo de tokens: no medido.
- **Verificación del orquestador (self):**
  - Prueba MCP con Claude Code (`claude -p --model haiku --strict-mcp-config --mcp-config .mcp.json`) en un proyecto temporal: recuperó la decisión sintética KIWIOBSIDIAN (`claude-haiku-5-5`, 4 turnos, 29 737 tokens ponderados, USD 0,0051). Sin memoria: respondió «unknown» (2 turnos, 21 448 tokens ponderados, USD 0,0038).
  - Hallazgo en la revisión del diff, corregido: `stop` podía matar un PID reutilizado tras un reinicio, a partir de un `memory.pid` obsoleto. Ahora solo mata los PID que siguen escuchando en los puertos del proyecto. Prueba nueva: `test_stop_never_kills_reused_pid`. Comprobado en vivo: start, stop, sin puertos en LISTENING.
  - `python -m unittest tests.test_memory` → Ran 13 tests, OK. `python -m unittest discover -s tests` → Ran 167 tests, OK. `python scripts/hub.py validate` → PASS.
  - Consumo del ejecutor: 827 116 tokens ponderados (transcripción; harness: 126 243), 63 herramientas, 1 932 s. El libro de presupuesto registró 0, así que la medición falló y el presupuesto de 50 000 se superó sin bloqueo.
  - Sin revisión de seguridad por presupuesto agotado (ver EXCEPTIONS).
- 2026-11-28 — Cierre de fase 5, sesión 2 (orchestrator, claude-opus-5-5):
  - PR #5 fusionado (`gh pr merge 5 --merge` → dc0b5a6; CI validation SUCCESS). PR #6 rebasado a main (`gh pr edit 6 --base main` → CLEAN). PR #6 sin fusionar.
  - external/agentmemory: `git diff --numstat` → 0 líneas y blob idéntico a HEAD; los 17 `M` son solo el chequeo de autocrlf. No se restauró ni descartó nada.
  - Agent Memory sigue bajo demanda: el único contacto es la entrada MCP y el sondeo de salud de bootstrap; ningún hook consulta memoria.
  - Diagnóstico del libro de presupuesto: se actualiza solo en el PreToolUse de la siguiente delegación y cuenta la primera línea por message.id (usage_tracker cuenta la última).
  - Diagnóstico de strategic-compact/context-budget: tier active, pero solo se instalan en proyectos destino; el hub no los tiene en .claude/skills.
  - Delegación P5-T2 (backend-engineer, sonnet) denegada por el guard de modelos: 827116 + 10000 > 50000. Ampliación de 50 000 no aplicable sin cambiar la política. Ejecutores en la sesión: 0. Opus: 390 410 ponderados (parcial).
  - `python scripts/phase_report.py check --usage-dir ""` → check: correcto.

### 2026-11-28 — HUB-015 — Fase 5.1: cierre de la fase 5
- **Parche del owner** (`docs/patches/phase-5.1-budget-ledger.patch`): `git apply --check -R` → sin errores (aplicado tal cual). El commit lo hace el owner: command_guard deniega preparar commits con archivos de hooks desde la sesión.
- **P5.1-T3 + T4** (backend-engineer, sonnet; una sola delegación): skills ECC `strategic-compact` y `context-budget` sincronizadas en `.claude/skills` y `.agents/skills` del hub (allowlist `HUB_ACTIVE_EXTERNAL`; validate compara sha256 con el registro); `memory.stop` verifica la identidad (línea de comandos y hora de creación) y no mata nada sin verificar (`unverified`).
- **Verificación del orquestador (self):** `python -m unittest tests.test_memory tests.test_hub` → Ran 30 tests, OK; `python scripts/hub.py validate` → PASS; Claude Code lista ambas skills como disponibles.
- **Consumo tras el ejecutor:** `budget status` → 191 812 ponderados tras SubagentStop, idéntico a usage_tracker. Ejecutor: 15 herramientas, 147 s, harness 81 461 sin ponderar. Orquestador: 160 935 ponderados (medición parcial).
- **Revisión de seguridad:** bloqueada; la fase 5.1 superó el presupuesto (191 812 frente a 50 000). PR #6 sin fusionar. Reporte: `docs/reports/PHASE_05_1_REPORT.md`.

## Fase 6 · 2026-11-28 · Codex CLI

- Se incluyó el TOML de proyecto en la instalación gestionada por manifiesto. Se reutilizaron las skills existentes y se documentó el contrato de traspaso con `codex exec`. Cambios localizados en `.codex/config.toml`, `AGENTS.md`, el instalador, el generador de reportes, sus pruebas y la guía de Codex.
- Decisión: solo lectura como valor inicial, edición explícita en el workspace y límites nativos de agentes. Revisión de seguridad: sin nuevos comandos MCP, credenciales, cambios de confianza global ni hooks de Codex. Un TOML personalizado permanece en destino y la propuesta se revisa en `.agent-hub/incoming/`.
- Evidencia: 36 pruebas focalizadas, validador del hub, compilación de los archivos Python tocados, descubrimiento de 45 skills mediante el servidor local y un turno autenticado de solo lectura. Los 13 fallos de aserción de la suite de presupuesto heredada se reprodujeron sobre `dd252ab`.
- El PR #7 se abrió sobre la rama del PR #6. El mantenedor conserva el control de la revisión y de cualquier conexión MCP. [PR #7](https://github.com/Peppe8044/my-agent-skill-hub/pull/7) · [Reporte de fase](reports/PHASE_06_CODEX_REPORT.md).

## 2026-11-28 · Fase 6.1

- Revisada la CI del PR #7 en Ubuntu y reproducidos los 13 fallos en Windows. Los datos de prueba carecían de `type: assistant`. Se alinearon con el formato de transcripción del controlador y se mantuvieron sus aserciones y límites.
- El instalador usa `templates/codex/config.toml` en los cuatro flujos. Las pruebas cubren instalación, creación, bootstrap, actualización de TOML gestionado y conservación byte a byte del personalizado. La guía documenta configuración MCP y el traspaso futuro de solo lectura.
- Pasaron 182 pruebas en Windows, la validación del hub, la compilación de los archivos modificados y `git diff --check`. GitHub y ClickUp respondieron a consultas de lectura en los conectores de sesión. La CLI nativa no pudo localizar `CODEX_HOME`.
- La escritura sobre `.codex/config.toml` y el índice Git fue denegada. La red bloqueó el push. Restan sincronizar el TOML del hub, publicar y comprobar la CI del nuevo SHA. Para rollback en un destino, recupera el TOML anterior desde el respaldo del instalador.
## 2026-11-28 · Fase 6.2

Se preparó el parche sobre `dd252ab` con los fixtures del presupuesto, la protección de parada de Agent Memory y la configuración optativa de memoria. El PR #7 recibe además el TOML de integraciones nativas desde el instalador. El app-server detectó los tres registros del proyecto y la llamada nativa de Context7 falló durante el handshake. La misma lectura directa por MCP HTTP funcionó. GitHub y ClickUp devolvieron 401 sin credenciales.

Windows completó 175 pruebas en la exportación del PR #6 y 178 en el árbol del PR #7. El motor temporal arrancó en loopback. El proceso ajeno siguió vivo después del intento de parada. CIM denegó la identificación del Compose real, por lo que su parada preservó estado. Tras la limpieza controlada quedaron los puertos libres y el estado `stopped`. No hubo ejecutores ni consumo de Claude. El uso de tokens de la sesión principal no se midió. La siguiente acción del mantenedor es publicar los cambios, verificar CI y completar el ciclo vivo y las lecturas nativas. [Reporte de fase](reports/PHASE_06_2_REPORT.md)
# Fase 6.3 · 2026-11-28

Se incorporó el lanzador de Codex, se deshabilitó por defecto el MCP independiente de GitHub en instalaciones y se documentó el opt-in con DPAPI en [MCP_SETUP.md](MCP_SETUP.md). El diagnóstico puede ejecutarse sin Claude y comprueba la presencia de la credencial solo por metadatos. Los tres conflictos del PR #7 se resolvieron en un clon temporal que conserva el contexto de las dos ramas. Se mantuvieron los parches locales y el submódulo.

La fase reutilizó la evidencia de conectividad aprobada. Pasaron 53 pruebas focalizadas, el validador, la compilación de Python y el control de diferencias. CIM sigue denegado y el apagado del motor vivo queda pendiente. La secuencia de fusión se documenta en el [reporte de fase](reports/PHASE_06_3_REPORT.md). Sesión principal sin medición de tokens y sin ejecutores.

CI del PR #6 verificada en `e6a9471`. El push de Git falló por autenticación y `codex_apps` requiere una aprobación no disponible para escribir. Se entrega `docs/patches/phase-6.3-pr7.bundle` para publicar el candidato y verificar la CI del PR #7.

## Fase 6.4 — 2026-11-28

Desde el clon limpio en `c469c9a`, se verificaron el gitlink, la referencia local de seguimiento y la ascendencia de `e6a9471`. Se consultó únicamente código fijado del proveedor en GitHub. `SECURITY_REVIEW.md` registra la evidencia de identidad, parada, aislamiento y entorno. `EXCEPTIONS.md` conserva el bloqueo de la revisión independiente. `CODEX_RECOVERY.md` recoge la recuperación observada y la reconciliación en clon paralelo. Se actualizaron el brief, el plan y los reportes de fase.

`python scripts/hub.py validate` pasó, con verificaciones de registros externos omitidas por falta de inicialización de submódulos. `git diff --check` pasó. El reporte 6.4 coincide con su JSON y `LATEST_REPORT.md` con el reporte generado. Se reutilizaron las 181 pruebas generales, las 16 focalizadas, CI de ambos PR y la parada Windows aportados por el mantenedor. Consumo de la sesión principal no medido. Cero ejecutores.

El mantenedor conserva el original intacto. La reconciliación queda preparada como procedimiento. La preparación de la fusión queda pendiente de corregir y verificar los hallazgos de parada y obtener revisión independiente.
