# QUALITY_REPORT — my-agent-skill-hub

## Fase 12.2 — Verificación de hooks

- 45 pruebas focalizadas y 190 pruebas en la suite completa aprobadas. También pasó la prueba aislada con el fixture final del ledger existente.
- `validate`, `report check` y `git diff --check` aprobados. `validate` omitió las comprobaciones externas y de ECC por falta de submódulos inicializados.
- Las regresiones comprueban dos verificaciones consecutivas, preservación byte por byte de un ledger con consumo y reservas, y ausencia de creación del ledger cuando no existe.
- Se cubren también un archivo de soporte alterado, un registro `SubagentStop` ausente y la aplicación de la política instalada.
- El laboratorio existente y `indie-game-studio` quedaron fuera de la verificación. `REAL_LAUNCH_APPROVED = False`.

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

## Fase 10.2 ? Reducci?n de contexto

- Suite completa: 159 pruebas. Focalizadas: reporte (12), pol?tica (14), instalaci?n (16) y bootstrap (7).
- Pasaron validate, report check, check-docs contra origin/main y diff check contra 66d15f4.
- JSON sem?nticamente id?ntico. Perfiles sincronizados. Los subm?dulos sin inicializar excluyeron verificaciones externas. Sin prueba de carga en Claude.

## Fase 10.3 — Control de presupuesto

- Cobertura sintética de la ruta de hooks, carrera entre procesos, reservas sin transcript, conciliación, límites, umbrales, separación de Opus, recuperación y estado legado o corrupto.
- Seguridad: el ledger contiene metadatos locales y conteos, sin mensajes de transcript. El bloqueo y la escritura atómica protegen la actualización concurrente. Las herramientas gestionadas protegen la ruta del ledger y los comandos de recuperación habituales. El shell general y la escritura externa al runtime quedan fuera de esa protección.
- Claude se omitió por alcance. La verificación de hashes externos se omitió por submódulos sin inicializar. Codex se inspeccionó mediante CLI local y esquema oficial. Consumo de esta sesión no medido. Sin ejecutores.
- Resultados y comandos reproducibles en PHASE_10_3_REPORT.md.

Verificación final aprobada con 52 pruebas focalizadas y 165 en la suite completa. Pasaron validate, report check, check-docs contra origin/main y diff check contra 93a9c01.

## Fase 10.4. Perfiles MCP

168 pruebas pasaron. Incluyen configuraciones nativas preservadas, migración al valor predeterminado, selección de perfiles, argumentos Claude y detención ante discrepancias Codex. Se comprobó el inventario real de configuración de Codex CLI con un directorio temporal y endpoints sintéticos o de registro, sin invocar herramientas remotas.

El filtrado opera por sesión. Los inventarios potencialmente sensibles de Codex quedan en memoria y los errores del perfil no imprimen su contenido. Los archivos nativos y las credenciales permanecen en sus ubicaciones. Quedan pendientes las pruebas con ambos modelos, políticas administradas, Apps en el host de escritorio y definiciones de herramientas. Validación estática omite hashes de submódulos ausentes. La reversión del perfil se hace con update --mcp-profile y para una sesión con launch --mcp-profile.


## Fase 10.6. Herencia permanente

Suite completa 168/168. Matriz de tres proyectos con los cuatro comandos y controles de integridad, perfiles, personalizaciones e idempotencia. Ciclo instalado de reportes probado antes y despues de update. La suite ejercito hooks con eventos sinteticos. Alcance, comandos y limites en reports/PHASE_10_6_REPORT.md.

## Fase 11.1 — Orquestacion multimodelo

- Suite completa con `python -m unittest discover -s tests -v`: salida 0.
- Contrato simulado: 5 pruebas. Cubren validacion, timeout, errores de
  proceso y de turno, duplicados, reentrada, presupuesto insuficiente y
  resultados incompletos.
- `validate`, `report check`, `check-docs --base origin/main` y
  `git diff --check`: salida 0. `validate` omitio hashes externos y ECC por
  submodulos ausentes. `check-docs` compara commits hasta HEAD.
- Bloqueado: admision obligatoria del lanzador, reserva compartida y verificacion
  de autenticacion, perfil y sandbox en un traspaso real. Ver ADR 0008.
- Cero invocaciones de Claude o Codex. Consumo de la sesion: no medido.

## Fase 11.2. Delegacion cooperativa controlada

- Suite completa con `python -m unittest discover -s tests -v`. Pasaron
  180 pruebas en 99.778 s con Python 3.13.15 en Windows.
- Pruebas focalizadas con `python -m unittest tests.test_delegation tests.test_delegation_contract -q`.
  Pasaron 12. Cubren proceso simultaneo, admision en ambos sentidos,
  caida con reserva persistente, duplicado, timeout, cancelacion,
  recuperacion, falta de cupo y de presupuesto y conciliacion de tokens.
- La matriz de herencia comprobo los archivos instalados, el cierre del
  lanzador y el valor predeterminado en actualizaciones de politica antigua.
  La preinspeccion de login y perfil se ejercito con dobles de prueba.
- Pasaron `validate`, `report check` y `git diff --check`. Validate omitio
  los hashes externos y ECC por submodulos sin inicializar.
  `check-docs --base origin/main` tambien paso sobre commits hasta HEAD.
- Runtime real pendiente. Las pruebas ejecutaron Python sintetico. El uso
  principal sin cache mas salida quedo sin medir.

## Fase 11.3.1

- Delegacion, contrato, perfiles y hooks: 46 pruebas aprobadas en 85.080 s.
  En Windows se ejercito un descendiente sintetico tanto en timeout como
  en cancelacion, ademas de un proceso que excede el limite de stdout.
- Generador de reportes: 12 pruebas aprobadas. Incluye render, seleccion
  de latest y deteccion de deriva para identificadores de tres niveles.
- Revision estatica del tag rust-v0.172.0 de Codex. El preflight se probo
  con sustitutos. No se ejecuto el binario Codex ni se inspecciono su
  almacen de autenticacion. Consultar SECURITY_REVIEW.md para los bloqueos.
- Prueba sintetica adicional. Windows entrego 64 KiB UTF-8 intactos por
  stdin y rechazo una solicitud de 64 KiB mas un byte.
- Suite completa con python -m unittest discover -s tests -q. Salida 0,
  184 pruebas en 322.057 s sobre la version final.
- validate, report check, check-docs --base origin/main y git diff --check
  pasaron. check-docs reviso commits hasta HEAD y se verifico por separado
  que los dos archivos del ledger documental estan en los cambios locales.
  Validate omitio hashes externos y ECC por submodulos sin inicializar.


## Fase 12.1

- Alta limpia con `hub.py new --name dungeon-architect --kind godot`.
  Se encontro el comando Pixel Art en el proyecto instalado. Manifiesto
  `minimal` y sin archivo `.mcp.json`.
- El CLI instalado renderizo cuatro fotogramas con Pillow 11.3.0, empaqueto
  el atlas y valido el sprite RGBA de 32x32 y el atlas RGBA de 128x32.
  El pin de Pillow 13.0.0 se conserva y queda sin ejecutar en esta fase.
- Godot Steam 4.7.2 headless termino con salida 0 en version, importacion
  y carga. `PIXEL_ART_OK` confirmo las cuatro celdas. El motor informo
  errores de certificados y de escritura en `user://` bajo el sandbox.
- `doctor --codex-only` y `validate` pasaron. La validacion omitio hashes
  externos y ECC por falta de inicializacion de submodulos. Codex real
  queda pendiente. Se ejercita su llamada de lanzamiento con dobles.
- `check-docs --base origin/main` paso sobre los commits hasta HEAD.
  Los cambios locales de CHANGELOG y WORK_LOG se comprueban en el diff.
- Un segundo proyecto con el perfil explicito `gamedev` heredo Pixel Art
  y conservo la lista MCP con `technical_docs`.
- Suite completa final con `python -m unittest discover -s tests -q`.
  Salida 0, 187 pruebas en 256.496 s en un reintento aislado. La primera
  corrida de 187 pruebas (393.702 s) fallo por el marcador de un
  descendiente y un directorio temporal ocupado en dos pruebas existentes
  de delegacion en Windows. Los fallos no se reprodujeron.
- `report check` y `git diff --check` pasaron. Las rutas nuevas tambien
  pasaron la revision de whitespace con `git diff --no-index --check`.


## Fase 12.3 - Eficiencia experimental

- Codex: reduccion agregada de tokens totales de 6.36%.
- Claude: reduccion total de 15.86%.
- Claude: incremento ponderado de 17.78%.
- Sobrecarga estimada de instrucciones en Codex: reduccion de 42.32%.
- Calidad sintetica: 7/7 respuestas correctas.
- Objetivo de reduccion total del 30%: no alcanzado.
- Seguridad integral y ahorro de cuota: pendientes de validacion.

## Fase 12.4

- Foco 63/63 (218.222 s). Suite completa 192/192 (281.977 s). Se ejercitaron altas, perfiles explícitos, actualización, manifiestos antiguos, personalizaciones, inventario propio, Godot y delegación bloqueada.
- Pasaron validate, report check, check-docs contra origin/main, diff check y ast.parse para los siete archivos Python modificados. Se comprobó por separado el ledger del árbol de trabajo porque check-docs revisa commits hasta HEAD.
- El lanzamiento y la descarga explícita se probaron mediante simulación. validate omitió hashes de submódulos y hooks ECC por falta de inicialización. Sin medición de consumo de la sesión ni prueba de runtime real.

## Fase 12.5.1

- 30 pruebas focalizadas finales en 54.599 s. La corrida complementaria de 41
  pruebas en 104.675 s incluyó herencia y delegación bloqueada. La primera
  ronda de 95 detectó dos fallos de respaldo y expectativas. Ambos pasaron
  tras la corrección. Suite completa de 201 pruebas en 318.348 s, una sola
  corrida y salida 0.
- Un fallo tras modificar settings y escribir parte del manifiesto restauró
  los bytes previos y permitió reintentar. Un fallo persistente dejó la
  marca y bloqueó launch. Rollback rechazó traversal, respaldo enlazado y
  manifiesto modificado. También se verificó el rechazo de junctions en Windows
  y la restauración de settings y hooks_state.
- Pasaron `validate`, `check-docs --base origin/main`, `git diff --check` y
  el análisis sintáctico de 12 archivos Python. `validate` omitió hashes
  externos y hooks ECC por submódulos sin inicializar.
- `report check` predeterminado devolvió 1 por deriva al incorporar el ledger
  local. `report check --usage-dir .agent-hub/nonexistent-phase-12-5-1-usage`
  devolvió 0 para todos los informes. Ambos informes se generaron con el
  directorio vacío para que cada fase use su evidencia declarada.
- Sin ejecución real de clientes, conexiones MCP ni prueba de aislamiento.
  `REAL_LAUNCH_APPROVED = False`. Consumo y costo de Codex no medidos.

## Fase 12.6

CI 46797275633 aprobado. Suite previa: 201 pruebas.
Laboratorio: integridad correcta, cero conflictos, 142 archivos.
Model Guard y Usage Tracker verificados dos veces.
Runtime independiente, aislamiento y componentes externos pendientes.
