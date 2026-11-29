# QUALITY_REPORT — my-agent-skill-hub

## Fase 6 — Codex CLI (Windows)

- 36 pruebas focalizadas correctas. Cubren instalación idempotente, perfil core, bootstrap, preservación del TOML local en update y generación de reportes con sufijo.
- `hub.py validate` y compilación de los módulos y pruebas modificados correctos. La CLI verificó la capa de proyecto activa, 45 skills y un turno autenticado.
- La suite ampliada presentó 13 fallos de aserción del presupuesto de Claude. La misma suite de herencia reprodujo los 13 fallos sobre `dd252ab`.
- El TOML aporta un valor inicial de solo lectura. La CLI sigue aplicando sus decisiones de confianza. Los MCP, el traspaso desde Claude y los comandos interactivos quedan fuera de la prueba funcional.

## Fase 4 — ECC selectivo, hooks, presupuesto de tokens e informes (rama `feat/ecc-hooks-integration`)

- **Pruebas:**
  - Suite completa en condiciones de CI (worktree limpio sin submódulos): **137 OK**. Con submódulos, antes de los ajustes finales: 135 OK.
  - Pruebas focalizadas de hooks, política e instalación: OK.
  - `validate`, `hooks registry --check` y `report check`: OK.
- **End-to-end en un proyecto temporal:**
  - Bootstrap con la segunda ejecución idempotente.
  - 5 hooks registrados una sola vez y `verify` 5/5.
  - `disable`, intento de desactivar `model_guard` (rechazado) y `rollback`: correctos.
  - Configuración global sin cambios.
  - 57 skills y 30 agentes disponibles.
  - Informe de 19 secciones generado dentro del proyecto.
- **Claude Code real:**
  - Bloquearon sus casos `command_guard`, `file_guard`, `config-protection` (node) y `model_guard` (Opus).
  - La delegación con Haiku se permitió.
  - `usage_tracker` registró el consumo.
- **Seguridad:**
  - Se revisó el código del único hook externo aprobado.
  - Hooks de memoria, captura y telemetría: solo inventario.
  - Las guardas fallan de forma cerrada.
  - `model_guard` no se puede desactivar.
  - Ver `docs/HOOK_SECURITY_REPORT.md`.
- **No ejecutado o pendiente:**
  - CI final del PR #4.
  - Bloqueo por presupuesto en una sesión viva (probado con transcripciones sintéticas).
  - La clasificación de los hooks inventariados no es una auditoría completa.
- **Estado:** APROBADO para revisión; la fusión requiere autorización del owner.

## Fase 3 — integración de capacidades externas (rama `feat/external-skills-integration`)

- **Versión/commit revisado:** commits de la rama `feat/external-skills-integration` creada sobre `main` en `97aedfa`, que es el merge del PR #2.
- **Formato, lint y tipado:** no configurados en el repositorio (solo stdlib). No ejecutados.
- **Pruebas unitarias:**
  - `python -m unittest discover -s tests`: **Ran 93 tests in 122.550s — OK**. Son 36 más que en la fase 2: 17 del escáner, 16 de instalación externa y catálogo, y otras de esfuerzo y guard.
  - Después se cambió `launch` para pasar `--effort`; `tests.test_bootstrap` dio 4 OK.
  - `python scripts/external_scan.py --check`: salidas deterministas y sin desviaciones.
- **Prueba end-to-end** (`scripts/smoke_bootstrap.py` en un proyecto temporal aislado): `ok: true`.
  - Agentes propios 30, skills propias 43, externas activas 14, skills de catálogo 981, agentes de catálogo 45, licencias copiadas 3, omitidas 0.
  - Nombres duplicados `[]`, errores de política `[]`.
  - `model_guard` presente y registrado; settings con `opus` y respaldo `sonnet`.
  - Segunda instalación: 0 cambios, 0 conflictos, 0 copias de seguridad nuevas.
  - `catalog.py search` funciona y el ciclo enable/disable es correcto.
- **Prueba real con Claude Code 2.1.332** en ese proyecto (`claude -p --agent orchestrator --model opus --strict-mcp-config`):
  - El `init` detecta las 57 skills del proyecto (43 propias y 14 externas activas), sin duplicados y con 0 skills del catálogo en contexto. Detecta los 30 agentes del hub.
  - Carga individual bajo demanda: `Skill(godot-patterns)`, y luego `catalog.py search` → `show` → lectura de las 5 primeras líneas de una sola skill del catálogo.
  - `researcher` con `haiku` se ejecutó en claude-haiku-5-5 con `effort: medium`.
  - `code-reviewer` con `model: opus` fue **bloqueado** por `model_guard`.
  - `researcher` con `effort: xhigh` fue **bloqueado**.
  - Coste 0,4532 USD.
  - `--effort high`: `perTurnEffort` pasa de `xhigh` a `high` (ver TOKEN_USAGE_REPORT).
- **Criterios de aceptación:**
  - Inventario automatizado de skills, agentes, hooks, MCP, scripts, dependencias, licencias, configuraciones y duplicados: `registry/EXTERNAL_SKILLS_INVENTORY.json`.
  - Clasificación por dominio y decisión con motivos: SKILL_COMPATIBILITY_REPORT.
  - Registro central de aprobados con procedencia (commit fijado, sha256 y licencia): `registry/external_capabilities.json`.
  - Las capacidades propias tienen prioridad: 3 colisiones con skills propias y 2 con agentes propios se descartaron.
  - Ningún agente externo con Opus, `inherit` o sin modelo; `validate` y `verify_project` lo comprueban.
  - Instalación automática en `install`, `new` y `bootstrap` (perfil `full`) con carga bajo demanda.
  - Actualización segura: verificación de sha256, commit y checkout limpio; copias de seguridad; `rollback`.
  - Los archivos personalizados se conservan y la versión del hub se deja en `.agent-hub/incoming/`.
- **Security review** (orquestador):
  - El escáner solo lee archivos; el único proceso que lanza es `git ls-tree`.
  - Del contenido externo nunca se copia código (las skills que dependen de scripts quedan como `requires-review`).
  - Hooks, MCP, plugins y servicios externos quedan solo en el inventario.
  - Seguridad: solo defensiva. 36 skills ofensivas rechazadas, tras corregir 10 falsos positivos defensivos con la regla R6b.
  - Se rechazan 22 skills y 1 agente con patrones inseguros.
  - Las escrituras del instalador se limitan al proyecto y no atraviesan symlinks. Se añadió validación de nombre y ruta en `catalog.py enable` con su prueba.
  - El contenido sin licencia no se redistribuye; OpenViking (AGPL-3.0, redistribuible bajo condiciones copyleft) queda separado por política del proyecto. La clasificación automatizada no equivale a una auditoría de seguridad completa. Las licencias MIT y Apache se copian junto al contenido.
- **Documentación:** README, AGENTS/CLAUDE (reglas de tokens), token-budget, skill `skill-catalog`, ADR 0005, EXTERNAL_INTEGRATIONS, EXTERNAL_SKILLS_REPORT, SKILL_COMPATIBILITY_REPORT, LICENSE_REGISTRY, TOKEN_USAGE_REPORT, WORK_LOG (HUB-010) y CHANGELOG.
- **No ejecutado:**
  - Revisión humana de las 181 skills que requieren revisión de scripts y de los 45 agentes de catálogo. Quedan fuera de los activos.
  - Servicios Agent Memory y OpenViking, y hooks de ECC (restricción vigente).
  - Ejecución de `hub.py launch` interactivo (se probó su comando en pruebas unitarias y el flag `--effort` en runtime).
- **Estado:** APROBADO para revisión del PR. La fusión queda pendiente de que el owner la autorice.
- **Revisor / fecha:** orquestador Opus (claude-opus-5-5), 2026-11-28.

---

## Historial — fase 2 (PR #2)

- **Versión/commit revisado:** rama `feat/indie-studio-agent-library`.
  - Merge de `main`: `da57564`.
  - Código: `f6c37f8`.
  - Documentación: `aef24f4`.
  - Informes, registro y ajuste del mensaje del hook: commit siguiente.
- **Formato y lint:** no hay linter configurado en el repositorio (solo stdlib, sin dependencias). No se ejecutó. Riesgo bajo: el CI tampoco lo exige.
- **Tipado / análisis estático:** no configurado. No se ejecutó.
- **Pruebas unitarias e integración:**
  - `python -m unittest discover -s tests -v`: **Ran 57 tests in 170.501s — OK** (checkout principal, código final).
  - Verificación por commit en worktrees limpios:
    - `f6c37f8`: validate PASS, 57 tests OK (59,6 s).
    - `aef24f4`: validate PASS, 57 tests OK (59,3 s).
  - `python scripts/hub.py validate`: PASS (30 agentes, 42 skills, 10 perfiles de stack). Ahora incluye la coherencia de los commits fijados de los submódulos.
  - `python scripts/hub.py doctor`: exit 0. 11 OK y 2 WARN (`core.longpaths` no activado; repositorio dentro de OneDrive).
  - `git submodule status`: los 8 submódulos en el commit fijado, sin `-`, `+` ni `U`.
  - Integración en runtime real: 3 ejecuciones `claude -p --agent orchestrator --model opus` (antes, control y después). Detalle en `docs/MODEL_ROUTING_REPORT.md`.
- **Criterios de aceptación verificados:**
  - Un ejecutor con `model: opus` es rechazado por `validate` (`tests/test_model_policy.py`).
  - Una llamada `model: opus` es bloqueada por el hook, tanto en las pruebas unitarias como en runtime real (llamada 5).
  - La política no impide usar Haiku: hay prueba unitaria de un ejecutor haiku aceptado, y en runtime researcher y memory-curator corrieron en `claude-haiku-5-5`.
  - Hay exactamente un agente Opus (orchestrator). Se rechazan `inherit`, IDs completos, `fork` y built-ins sin modelo.
  - El esquema de `MODEL_POLICY.json` exige tipos y rangos: 1 ejecutor por defecto, máximo 3 en paralelo y máximo 2 reintentos.
  - El perfil `full` sigue siendo el predeterminado. Omite MCP duplicados por nombre o URL en los ámbitos proyecto, usuario, local y runtime. Conserva los servidores y la configuración del proyecto. Deja en `.agent-hub/incoming/` las versiones del hub de los archivos que el proyecto modificó.
  - `doctor` comprueba el entorno y nunca invoca el CLI de Ollama.
  - Ningún agente, skill, submódulo ni componente del instalador se perdió en la fusión. `validate` confirma 30/42/8.
- **Security review** (orquestador Opus, revisión del diff):
  - El hook falla de forma cerrada ante cualquier excepción o entrada malformada.
  - `MODEL_POLICY.json` puede restringir la lista de modelos permitidos, pero no ampliarla más allá de sonnet/haiku (prueba `test_policy_file_cannot_widen_executors`).
  - Ningún `subprocess` usa `shell=True`; todos tienen tiempo límite.
  - El escaneo de MCP solo informa nombres y URLs normalizadas, nunca cabeceras, variables de entorno ni tokens de `~/.claude.json`. Las pruebas no leen el `~/.claude.json` real.
  - No se activó código externo de `external/`. El único hook instalado es el propio.
  - No hay secretos en los commits. El token de `gh` está en el keyring del sistema y no se ha impreso.
- **Documentación:**
  - Actualizados: AGENTS.md, CLAUDE.md, README.md, agents/, orchestrator y supervisor, la skill token-budget (3 copias idénticas), AGENT_RUNS, documentación en docs/, ADR 0003 y ADR 0004, WORK_LOG (HUB-009), CHANGELOG y MODEL_ROUTING_REPORT.
  - El historial (HUB-002, 0.2.0 y 0.3.1) se conserva marcado como sustituido.
- **Pruebas NO ejecutadas, motivo y riesgo:**
  - `install`/`bootstrap` sobre un proyecto real: no se ejecutaron porque escribirían `.mcp.json`. La restricción vigente prohíbe instalar MCP nuevos. Riesgo medio, cubierto por pruebas con directorios temporales.
  - `launch` real: no se ejecutó porque abre una sesión interactiva. Las comprobaciones de entorno de `launch` sí están cubiertas por pruebas.
  - `ANTHROPIC_DEFAULT_*_MODEL` y Agent Teams en runtime: no se probaron; solo hay rechazo estático.
  - Lint y tipado: no configurados.
  - GitHub Actions: pendiente; se comprueba tras el push.
- **Estado:** APROBADO para revisión. La fusión está BLOQUEADA hasta que el owner la autorice y la CI pase en verde.
- **Revisor / fecha:** orquestador Opus (claude-opus-5-5), 2026-11-28. Ejecutores: claude-sonnet-5-5 (código y documentación) y claude-haiku-5-5 (entorno).

## Fase 6.1 · Codex

- `python -m unittest discover -s tests` salió con código 0 en Windows (182 pruebas). La suite verifica la denegación de delegaciones agotadas y la reconciliación del TOML.
- `python scripts/hub.py validate`, `python -m compileall -q` sobre los archivos Python modificados y `git diff --check` pasaron.
- Revisión de seguridad. La red se habilita en el sandbox workspace-write de los proyectos de confianza. Los permisos externos siguen bajo control del runtime. Los ejemplos MCP remiten a autenticación local mediante OAuth o una variable de entorno.
- Validación del PR #7 pendiente de publicación. Validación nativa MCP bloqueada por la falta de un directorio de configuración resoluble en la sesión.
## Fase 6.2

- `python -m unittest discover -s tests` pasó en Windows con 178 pruebas en el árbol del PR #7 y 175 en la exportación del PR #6.
- `python scripts/hub.py validate`, `python -m compileall -q scripts tests` y `git diff --check` pasaron en el workspace. La validación de la exportación pasó con omisiones explícitas para gitlinks y submódulos.
- Se verificaron el arranque real, loopback, estado saludable y la supervivencia de un proceso ajeno. El stop del motor vivo quedó bloqueado por CIM. Referencias y evidencia en [SECURITY_REVIEW.md](SECURITY_REVIEW.md).
- Context7 respondió directamente por MCP HTTP. La lectura nativa de Codex quedó bloqueada en el handshake. GitHub y ClickUp requieren credenciales nativas. CI de los nuevos cambios pendiente de publicación.
