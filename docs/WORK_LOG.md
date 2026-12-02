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
# Fase 10 — Diagnóstico P0, 2026-11-29

- Alcance aislado desde `dc0b5a6`. Diagnóstico, plan, criterios A/B e informe en `docs/PHASE_10_DIAGNOSTICO.md` y `docs/reports/`.
- Fixture sintético confirma guard 1 frente a tracker 7 con snapshots del mismo mensaje. `python -m unittest discover -s tests -p test_model_guard.py` pasó 19 pruebas. Se generó y validó el informe. Sin prueba A/B ni medición del consumo de sesión.
- Queda pendiente corregir la paridad de conteo, luego aplicar los controles por etapas y medir. Los cambios actuales son documentales.

## Fase 10.1 — Conteo y skills

- Contador compartido en `.claude/hooks/token_usage.py`. Guard y tracker conservan el último valor explícito de un snapshot acumulativo. Bloqueos y escritura atómica preservan el estado existente. Registro de hooks e instalador actualizados.
- Precarga de 115 a 87 referencias y de 18 a 0 perfiles por encima de tres. Fuentes y perfiles Claude actualizados. Se mantienen las 43 skills y los controles aplicables bajo demanda.
- Pasaron 19 pruebas del guard, 4 del contador y 16 del instalador (15 de suite y 1 de actualización focalizada), además de `hub.py validate` y `git diff --check`. Validación externa omitida por falta de submódulos. Sin medición de cuota ni ejecución de Claude.


## Checkpoint final ? 2026-11-29

Se consolidaron las evidencias en una rama local separada. PR draft pendiente de autenticaci?n GitHub.

## Fase 10.1.1 — CI del PR 11, 2026-11-29

- Base `a9d1650b434e28992a90b7f917898b40e9fde91b`. `tests/test_external_install.py` copia el módulo obligatorio al Hub sintético. `scripts/hooks_manager.py` usa la primera ruta del registro para identificar y ejecutar el guard. El resultado 0/0 provenía de ejecutar el módulo de soporte. Se conservaron las aserciones y la política del guard.
- `python -m unittest tests.test_external_install tests.test_hooks_manager` aprobó 30 pruebas. `python -m unittest discover -s tests` aprobó 159. `python scripts/hub.py validate` pasó con las comprobaciones externas omitidas por submódulos sin inicializar. `python scripts/hub.py report check` y `git diff --check` pasaron. El chequeo adicional `check-docs --base origin/main` quedó sin verificar porque falta esa referencia local.
- Changelog e informe 10.1 actualizados con un addendum breve y copia regenerada en `LATEST_REPORT.md`. Consumo de sesión no medido. Pendiente que el mantenedor publique los cambios en la rama del PR.

## 2026-11-29 ? Fase 10.2, PR 11

Reducir instrucciones repetidas en AGENTS.md, CLAUDE.md, MODEL_POLICY.json y ambos perfiles orchestrator. La pol?tica JSON conserva sus valores. La importaci?n expl?cita carga el acuerdo en Claude. Los perfiles conservan su contrato de ejecuci?n y precarga. El instalador existente resuelve conflictos mediante su manifiesto y conserva archivos personalizados.

La reducci?n en fuentes es 14.821 ? 10.087 bytes UTF-8 con LF, un 31,94 %. Con copias y plantillas, 33.882 ? 21.203 bytes, un 37,42 %. El arranque de Claude para los componentes medidos baja de 20.882 a 9.684 bytes, un 53,63 %. Estimaci?n de tokens por bytes ? 4. Consumo de sesi?n no medido. Sin ejecutores.

El comando `python scripts/hub.py sync` encontr? la copia Codex protegida. Se conservaron sincronizadas las tres copias existentes de token-budget. ECC no est? inicializado. Se mantuvieron las referencias bajo demanda y se a?adi? un procedimiento local para medici?n y compacci?n. Se revisaron seguridad, presupuestos, autorizaci?n de excepciones y manejo de reportes privados.

La plantilla y el generador admiten un traspaso breve opcional. El reporte de fase registra pruebas, limitaciones y evidencia. Para verificar o revertir, compare contra 66d15f4, mantenga juntas las copias gestionadas y regenere el reporte y el traspaso. Responsable del siguiente paso: revisi?n del PR 11.

## 2026-11-29 — Fase 10.3, PR 11

Objetivo y aceptación en PROJECT_BRIEF y TASK_PLAN. Base `93a9c01`. Se amplió el flujo existente de MODEL_POLICY, model_guard y usage_tracker con la biblioteca estándar y el ledger actual. Se mantuvo el lanzador y el contador compartido de snapshots. La revisión del launcher confirmó que conserva la fase y aborta si el guard rechaza el cambio. La renovación manual de hashes preservó las entradas externas previamente inventariadas.

Se revisaron carreras, estado corrupto, reservas sin transcript, persistencia de consumo legado, permisos de edición y ausencia de captura de contenido. Las pruebas y limitaciones quedan en QUALITY_REPORT y en el informe 10.3. El mantenedor puede verificar con los comandos del informe. La reversión debe abarcar código, política y hashes de hooks, y conservar el ledger local y sus copias antes de cualquier cambio de esquema. Siguiente responsable: mantenedor del PR 11.

Verificación final aprobada con 52 pruebas focalizadas y 165 en la suite completa. Pasaron validate, report check, check-docs contra origin/main y diff check contra 93a9c01.

## 2026-11-29 America/Santiago. Fase 10.4, perfiles MCP

PR 11, base 6cebdb3. Objetivo: reducir definiciones iniciales y preservar configuración personalizada. Cambios en scripts/mcp_profiles.py, bootstrap, instalador, CLI, registro y pruebas. El manifiesto conserva el perfil y el launcher filtra las integraciones en cada sesión. ADR 0005 recoge la decisión.

Codex CLI 0.172.0 con CODEX_HOME temporal: tres servidores configurados habilitados antes, cero en minimal. GitHub deduplicado y Apps/plugins desactivados por opciones de sesión. Claude comprobado con llamadas simuladas. El alcance se limitó a selección y configuración por falta de telemetría en tiempo real. No se midieron herramientas activas ni tokens del turno. No hubo ejecutores.

Suite completa: 168 pruebas. Validate pasó con submódulos sin inicializar. Reporte, comandos y límites en reports/PHASE_10_4_REPORT.md. Pendiente para verificación autorizada por el mantenedor: sesión real por cliente y recuento de herramientas/contexto.

## 2026-11-29 · Piloto A/B 10.5.0

PR 11. Se preparó docs/reports/PHASE_10_5_PILOTO.md con árboles y hogares separados, rúbrica clamp y comparación JSON/Markdown. Se comprobó la sintaxis, deduplicación y aritmética con eventos sintéticos, la rúbrica con fixture correcto e incorrecto y el preflight real de minimal mediante sustitución de la llamada final. Sin sesiones, acceso externo ni cambios al launcher. El mantenedor ejecutará el par con inferencia local. Caché y ahorro sin medir.

## 2026-11-29 (America/Santiago) - Fase 10.5.3

- Registrada la evidencia del mantenedor sobre codex sandbox :workspace, incluida la lectura externa permitida. Alcance limitado al proceso hijo y casos probados.
- Actualizado docs/reports/PHASE_10_5_PILOTO.md con un solo par AB. Se exige evidencia de la sonda en la herramienta de terminal de cada exec. A y B solicitan la misma politica. El launcher de B conserva sus controles propios. El modelo se elige al ejecutar.
- Verificacion local sin inferencia. Compilacion del Python, parseo de PowerShell y casos JSONL sinteticos aprobados. Se comprobaron sonda presente, ausente, comando distinto, escritura externa, MCP observado, lanzamiento sin resultado y contadores. Se revisaron las rutas versionadas de configuracion Codex y los enlaces de ambos commits.
- Limites. La sonda consume tokens en ambos brazos y cubre un destino TCP y una ruta externa. La politica de aprobacion y de integraciones se solicita por argumentos y se observa en eventos. El inventario efectivo completo queda sin medir. La rubrica sigue requiriendo confinamiento externo.
- Siguiente paso a cargo del mantenedor. Ejecutar el bloque en el entorno aislado. Consumo principal sin medir, sin ejecutores. Comparaciones y datos efectivos pendientes.


## Fase 10.6. Herencia permanente

2026-11-29 (America/Santiago). Validacion de herencia sobre a253a9d para el PR 11. Se cambiaron solo el brief, plan, ledger, registro de calidad y reportes por ausencia de defectos observados. Suite 168/168, validate y check-docs contra origin/main con salida 0. Los hooks recibieron eventos sinteticos. Sin medicion del consumo principal ni ejecutores. El mantenedor conserva el siguiente paso de revisar y confirmar los cambios, con el piloto A/B suspendido.

## 2026-12-24 — Fase 11.1

Objetivo: traspaso controlado desde Opus a Codex sobre f733200. Se revisaron el
lanzador y guia de PR 7 y los perfiles y hooks de PR 11. Se mantuvo Python
estandar. El ADR 0008 registra el conflicto de shell y las opciones de control.

Se agregaron el contrato y simulador en `scripts/delegation_contract.py`,
sus pruebas y la guia `docs/CODEX.md`. Se actualizaron brief, plan, changelog,
calidad, seguridad y reportes. Las cinco pruebas enfocadas y la suite completa
salieron 0, al igual que validate, report check, check-docs y diff check.
La validacion externa y ECC quedo omitida por submodulos ausentes.

El mantenedor debe decidir la frontera de ejecucion antes de activar el
lanzador y conectar la reserva. Sin inferencia ni cambios en credenciales o
configuracion global. Fase 11.2 sin iniciar.

## Fase 11.2

Inicio. Objetivo cooperativo sobre 414f49f. Se eligieron Python y las
dependencias existentes para compartir la transaccion con el hook Claude.
El ADR 0008 recoge el alcance y la activacion queda pendiente de revision.

2026-11-29. Cierre de implementacion. Se integraron `scripts/delegation.py`,
el contrato, los hooks de presupuesto, MODEL_POLICY, el instalador y sus
pruebas. Se actualizaron hashes propios conservando las entradas externas
del registro. Se eligio un cargo Codex de entrada total mas salida por fase,
con UUID conservados entre fases y retencion de cupo al perder telemetria.
ADR 0008 documenta la frontera cooperativa y CODEX.md el procedimiento del
operador. Suite 180/180, foco 12/12, validate, report check, check-docs y diff
check con salida 0. Los hashes de submodulos externos y ECC quedaron sin
verificar. Se reviso la compuerta cerrada con pruebas sinteticas. Runtime
real y consumo principal no medidos. El mantenedor debe aprobar la revision
de seguridad antes de activar. No se inicia una fase posterior.

## 2026-11-29 | Fase 11.3.1

Base 2b53d64, PR 11. Preparar el lanzador para revision independiente.
Cambios en scripts/delegation.py, scripts/delegation_contract.py,
scripts/mcp_profiles.py, el hook model_guard y sus registros. Se mantuvieron
Python y los mecanismos de admision existentes. Se acoto el I/O con pipes
y se uso un Job Object nativo antes de liberar el ejecutable en Windows.
Pruebas focalizadas de delegacion, contrato, perfiles y hooks: 46 aprobadas.
Se actualizo el hash local conservando el inventario ECC versionado. El
renderizador admite informes como 11.3.1. Evidencia
restante en QUALITY_REPORT.md y reports/PHASE_11_3_1_REPORT.md.

El mantenedor y el revisor independiente deben comprobar el acceso efectivo
a credenciales, las capas de configuracion y la red del sandbox objetivo.
La compuerta REAL_LAUNCH_APPROVED queda en False. Inferencia e invocaciones
de ejecutores reales: cero. Consumo del orquestador: no medido.

La suite final paso 184 pruebas. En corridas intermedias se detectaron
dos errores de bootstrap por el hash anterior y una discrepancia de
copias durante una edicion concurrente del lanzador. Las pruebas sobre
la version final estable cubrieron bootstrap e instalacion. Pasaron
validate, report check, check-docs y diff check. Para revertir, conservar
el ledger y revertir los cambios versionados con la compuerta cerrada.


## 2026-11-29 (America/Santiago) - Fase 12.1

- Objetivo del mantenedor. Preparar una candidata local para Dungeon
  Architect desde PR 11, base f6d528f.
- Inventario acotado a los diffs de PR 7, 8, 9 y 11. `STACK_DECISION.md`
  registra los commits, rutas, decisiones de integracion y compatibilidad.
- `scripts/bootstrap.py`, `scripts/doctor.py`, `scripts/hub.py`,
  `scripts/project_install.py` y `templates/codex/config.toml`
  adaptan las capacidades locales de Codex y la instalacion Godot.
  `stacks/catalog.json` y `tools/pixel-art/` aportan la toolchain.
- Se probo sobre un proyecto generado por el CLI. Pixel Art produjo y
  valido cuatro fotogramas con Pillow 11.3.0. Godot headless importo
  ambos PNG y devolvio `PIXEL_ART_OK` y salida 0. La captura directa
  del proceso resolvio el codigo de salida vacio de PowerShell.
- `doctor --codex-only`, `validate` y `check-docs --base origin/main`
  pasaron. Sin ejecuciones de inferencia ni arranque de Claude. Consumo
  principal de entrada sin cache mas salida no medido. Cero ejecutores.
- La revision de seguridad conserva el perfil MCP minimal, la compuerta
  real cerrada y las restricciones de red y aprobacion. Los avisos de
  Godot y las limitaciones de Codex y Pillow constan en QUALITY_REPORT
  y SECURITY_REVIEW. El mantenedor recibe la candidata para revision.
- Suite final aislada, 187 aprobadas en 256.496 s. QUALITY_REPORT conserva
  el resultado del intento previo y los avisos del motor.
- `report render` y `report latest` generaron 12.1. `report check` y
  `git diff --check` pasaron. El arbol queda pendiente de commit local.

## Fase 12.2 — Aislamiento de verify

- En la base `e38002f` de PR 12, la prueba benigna de `model_guard` dejaba una reserva `researcher` en la sesión `hooks-verify` del ledger objetivo. Una segunda corrida alcanzaba el límite de concurrencia.
- `scripts/hooks_manager.py` verifica registros por evento y matcher y comprueba hashes en origen. Ejecuta las copias de los hooks con la política y las entradas instaladas del perfil en un proyecto temporal, que recibe cualquier estado sintético.
- `tests/test_hooks_manager.py` cubre ambas condiciones del ledger, resultados repetibles y detección de cambios en soporte, registro y política local.
- Pasaron 45 pruebas focalizadas, la regresión aislada con el fixture final, las 190 pruebas de la suite, `validate`, `report check` y `git diff --check`. Las comprobaciones externas y de ECC se omitieron porque los submódulos no están inicializados.
- La evidencia y limitaciones quedan en `docs/reports/PHASE_12_2_REPORT.md`. Entrega para revisión local con `REAL_LAUNCH_APPROVED = False`.


## 2026-12-01 - Fase 12.3

Piloto de eficiencia completado con cinco inferencias Codex y dos Claude Haiku. Todas las respuestas evaluadas fueron correctas. Se conservaron las evidencias locales. Sin cambios funcionales ni activacion de integraciones. Revision de seguridad pendiente.

## Fase 12.4

2026-12-01 (America/Santiago). Se ajustaron los puntos de entrada locales para instalar core/minimal sin descargar ni sondear integraciones por defecto. Se conservaron los perfiles existentes y se bloqueó la inferencia de paquete cuando falta el dato del manifiesto. Codex verifica el endpoint registrado antes de reutilizar un servidor habilitado. El informe enumera código, pruebas, documentación y decisiones.

Pasaron 63 pruebas focalizadas y 192 de la suite. Pasaron la validación del Hub, la sintaxis Python, la comprobación del informe, el control documental y el diff check. Los submódulos sin inicializar limitaron la validación externa. El mantenedor conserva la revisión independiente y la autorización de cualquier prueba real. Para revertir el código de la fase, aplicar el diff inverso de esta entrega local tras revisar solapamientos. Los proyectos sintéticos fueron temporales.

[Informe de fase 12.4](reports/PHASE_12_4_REPORT.md)

## Fase 12.5 — Revisión independiente parcial

Se registró la evidencia suministrada. Un security-reviewer Sonnet reportó
61983 tokens brutos, tres herramientas y 67.2 s. Claude mostró 5m 58s en
total. Opus y el consumo ponderado quedaron sin medir. Los hallazgos, las
omisiones y los veredictos constan en el [informe de revisión](reports/PHASE_12_5_REPORT.md)
y [AGENT_RUNS](AGENT_RUNS.md).

## Fase 12.5.1 — Hardening restringido

2026-12-01 (America/Santiago). Se corrigieron SEC-03 y SEC-04 y se reforzaron
SEC-06, SEC-07 y SEC-08. El instalador conserva archivos personalizados, deja
propuestas en incoming y marca las operaciones incompletas. El mantenedor
conserva la decisión de publicación y revisión de riesgos pendientes.

El [informe de fase](reports/PHASE_12_5_1_REPORT.md) enumera rutas, evidencias y
límites. [Calidad](QUALITY_REPORT.md) recoge comandos y resultados. Para
revertir esta entrega local, revisar solapamientos y aplicar el diff inverso.
Las instalaciones sintéticas fueron temporales. El procedimiento de
[recuperación de proyectos](INTEGRATION_BOOTSTRAP.md#revisión-instalada-y-recuperación)
describe las copias verificadas y la intervención manual.

## Fase 12.6 - Cierre de validacion

Instalacion real core/minimal desde 32ba908, 142 archivos gestionados,
30 agentes y 43 skills por runtime. Integridad y dos verificaciones
de hooks aprobadas. Actualizacion explicita sin conflictos.
Ledger no creado ni alterado. Sin nuevas inferencias de Claude o Codex.

El mantenedor aprobo Stable Restricted y autorizo el merge del PR 12.
