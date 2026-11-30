# Reporte de fase 12.1: Consolidacion Game Studio Core

Documento sintético generado de forma determinista. No incluye registros completos.

## 1. Número de fase y objetivo

Fase 12.1: Consolidacion Game Studio Core

Objetivo: Preparar el Hub candidato para Dungeon Architect sobre PR 11.

## 2. Resumen ejecutivo

- Un proyecto nuevo de tipo Godot hereda el CLI Pixel Art y su demo con el perfil MCP minimal.
- La prueba headless verifico la importacion, la textura RGBA y las cuatro celdas del atlas generado.
- Codex independiente usa workspace-write y approval never, con red de herramientas desactivada. La compuerta de delegacion real sigue cerrada.

## 3. Estado inicial y estado final

**Estado inicial:**
- Rama integration/game-studio-core, base f6d528f de PR 11. CI de la base aprobado segun el encargo.
- PR 7 aporta configuracion y diagnostico independiente. PR 8 decide usar Godot CLI. PR 9 aporta Pixel Art.

**Estado final:**
- El instalador gestiona el TOML de Codex y selecciona los archivos Pixel Art por tipo godot o project.godot en raiz. Un conflicto de TOML conserva el archivo local y prepara la propuesta en incoming.
- Los hooks, presupuestos, perfiles MCP y reportes historicos de la base se conservaron. LATEST_REPORT apunta a 12.1.
- REAL_LAUNCH_APPROVED = False.

## 4. Componentes implementados

- Codex local, diagnostico offline y preflight MCP del Hub.
- Godot CLI existente, Python/Pillow y fixtures de cuatro fotogramas.

## 5. Archivos creados y modificados

Creados:
No registrado en la evidencia disponible.

Modificados:
- scripts/bootstrap.py, scripts/doctor.py, scripts/hub.py, scripts/project_install.py
- stacks/catalog.json
- tests/test_bootstrap.py, tests/test_doctor.py, tests/test_inheritance.py
- docs/CHANGELOG.md, docs/CODEX.md, docs/PROJECT_BRIEF.md, docs/QUALITY_REPORT.md
- docs/SECURITY_REVIEW.md, docs/TASK_PLAN.md, docs/WORK_LOG.md y docs/reports/LATEST_REPORT.md

## 6. Versiones y dependencias

- Python 3.13.15, Git 2.55.0.windows.5, Godot 4.7.2.stable.steam.ed1daf0bf.
- Pillow 11.3.0 preexistente para la prueba local. Pillow 13.0.0 es el pin de PR 9.

## 7. Comandos relevantes ejecutados

- `python scripts/hub.py new --name dungeon-architect --kind godot --directory <temporal>`: Salida 0. Manifiesto minimal y sin .mcp.json.
- `python tools/pixel-art/sprites.py doctor`: Salida 0. Pillow 11.3.0 y editores ausentes de PATH.
- `python tools/pixel-art/sprites.py render <cuadricula> --palette <paleta> --out <fotograma>`: Salida 0 para cada una de las cuatro cuadriculas instaladas.
- `python tools/pixel-art/sprites.py pack <cuatro PNG> --width 32 --height 32 --out <atlas>`: Salida 0. Tira RGBA con cuatro celdas.
- `python tools/pixel-art/sprites.py validate <PNG> --width 32 --height 32 --frames <1 o 4>`: Salida 0. PNG de 32x32 y tira de 128x32.
- `godot --headless --path <demo> --import y --script res://check_import.gd`: Salida 0 en ambas operaciones, PIXEL_ART_OK. Avisos del almacen de certificados y user:// en el sandbox.
- `python scripts/hub.py doctor --codex-only`: Salida 0. Codex detectado por PATH sin iniciar clientes.
- `python -m unittest discover -s tests -q`: Primera corrida de 187 pruebas, salida 1 en 393.702 s. Reintento aislado, salida 0, 187 pruebas en 256.496 s.
- `python scripts/hub.py validate`: Salida 0. Hashes externos y ECC omitidos porque los submodulos no estan inicializados.
- `python scripts/hub.py check-docs --base origin/main`: Salida 0 sobre commits hasta HEAD. Los deltas locales de CHANGELOG y WORK_LOG se inspeccionan por separado.
- `python scripts/hub.py report render --data docs/reports/data/PHASE_12_1.json y report latest`: Render determinista y actualizacion del indice a 12.1.
- `python scripts/hub.py report check y git diff --check`: Salida 0. Reportes reproducibles y diff sin errores. Los archivos nuevos se comprobaron tambien con git diff --no-index --check.

## 8. Resultados reales de pruebas

| Prueba | Estado | Evidencia |
|---|---|---|
| Suite completa | ✅ pasó | 187 pruebas en el reintento aislado. Los dos fallos previos de delegacion de Windows no se reprodujeron. |
| Herencia Godot y Codex | ✅ pasó | TOML seguro, lanzamiento sintetico, minimal y gamedev, y reconciliacion que preserva el TOML editado. |
| Godot CLI y Pixel Art heredados | ✅ pasó | Proyecto limpio, cuatro renders, empaquetado, validacion y PIXEL_ART_OK con los PNG regenerados. |
| Codex real y Pillow 13.0.0 en esta fase | ⏳ pendiente | Diagnostico offline y comprobacion sintetica de argumentos. Sin inferencia ni instalacion de dependencias. |

## 9. Evidencia de funcionamiento

- docs/STACK_DECISION.md registra los SHA completos y la procedencia por ruta.
- Un segundo proyecto nuevo de tipo godot con perfil gamedev explicito recibio Pixel Art y mantuvo la lista original con technical_docs.
- Dos corridas preliminares de 186 pruebas pasaron. La primera corrida con 187 pruebas fallo por el marcador de un descendiente y un directorio temporal ocupado en las pruebas sinteticas de delegacion en Windows.
- Los intentos iniciales del smoke test fallaron por argumentos del CLI y captura de salida en PowerShell. La ejecucion final uso el slug valido y capturo el codigo del motor con Python.
- Sesion principal, entrada sin cache mas salida: no medida. Ejecutores reales: cero invocaciones.

## 10. Riesgos y hallazgos de seguridad

- Siguen abiertos los bloqueos de Codex cooperativo documentados en ADR 0008.
- La sesion valida Pillow con la version instalada. El pin conservado requiere un entorno autorizado para su verificacion.
- Godot emitio errores de certificado y escritura en user:// dentro del sandbox. La verificacion de importacion y carga local termino con salida 0.

## 11. Decisiones técnicas y justificación

- Usar Godot CLI con el instalador existente: La prueba headless cubre el flujo de sprites sin ampliar el perfil MCP.
- Reusar el lanzador independiente de PR 11: Permite adaptar la configuracion de PR 7 y dejar vigentes los controles del perfil MCP.

## 12. Consumo de tokens por agente y modelo

No registrado en la evidencia disponible.

## 13. Costos medidos

No registrado en la evidencia disponible.

## 14. Duración de la fase

Suite final en Windows: 256.496 s. Duracion total de la fase no medida.

## 15. Problemas encontrados y soluciones

No registrado en la evidencia disponible.

## 16. Componentes pendientes

- Revision y aprobacion independiente antes de cualquier activacion de delegacion real.
- Comprobacion del pin de Pillow y del cliente Codex real en entornos autorizados.

## 17. Decisiones que requieren autorización

- Integracion local selectiva sobre f6d528f. Sin instalacion, inferencia, cambios globales, publicacion ni fusion.

## 18. Commits, Pull Requests y enlaces

**Commits:**
- f6d528f (base)
- 7e4c516 y d9ffda8 (Codex)
- 73a6d69 y 357bdea (Godot)
- bfd6cc0 (Pixel Art)

**Pull Requests:**
- PR 7
- PR 8
- PR 9
- PR 11 (base)

**Enlaces:**
No registrado en la evidencia disponible.

## 19. Recomendación para la siguiente fase

Entregar la candidata y comandos de commit. Para revertir una actualizacion de proyecto, usar hub.py rollback con su backup y conservar los archivos locales. La fase se cierra aqui.
