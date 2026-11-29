Copia de PHASE_08_REPORT.md

# Reporte de fase 08: Pixel art toolchain

Documento sintético generado de forma determinista. No incluye registros completos.

## 1. Número de fase y objetivo

Fase 8: Pixel art toolchain

Objetivo: Generar, editar, validar e importar sprites PNG en Godot mediante herramientas locales reutilizables.

## 2. Resumen ejecutivo

- Perfil opt-in del Hub con CLI Python, demo original y guía para Claude Code y Codex.
- Godot headless importó dos texturas y cargó un sprite RGBA de 32×32 y cuatro celdas de 32×32 desde una tira RGBA de 128×32.
- LibreSprite 1.3 quedó aislado y su exportación por lotes falló. Pillow completó el flujo.
- Consumo sin caché del agente principal y costo del runtime no medidos. Sin ejecutores.

## 3. Estado inicial y estado final

**Estado inicial:**
- Pillow 11.3.0 presente en Python base. LibreSprite y Aseprite ausentes del PATH y de la biblioteca Steam indicada.
- Godot Steam existente.

**Estado final:**
- CLI local con Pillow 13.0.0, fuentes editables y PNG listos para importar.
- ZIP oficial de LibreSprite extraído en workspaces/pixel-art. Sin instalaciones ni configuración global.

## 4. Componentes implementados

- CLI doctor, render, pack y validate.
- Demo Godot con ResourceLoader, CompressedTexture2D, AtlasTexture y SpriteFrames.
- Perfil godot-pixel-art en stacks/catalog.json.

## 5. Archivos creados y modificados

Creados:
- tools/pixel-art/demo/check_import.gd
- tools/pixel-art/demo/creature-sheet.png
- tools/pixel-art/demo/creature.png
- tools/pixel-art/demo/frames/00.txt
- tools/pixel-art/demo/frames/01.txt
- tools/pixel-art/demo/frames/02.txt
- tools/pixel-art/demo/frames/03.txt
- tools/pixel-art/demo/palette.json
- tools/pixel-art/demo/project.godot
- tools/pixel-art/PROJECT_BRIEF.md
- tools/pixel-art/README.md
- tools/pixel-art/requirements.txt
- tools/pixel-art/sprites.py
- tools/pixel-art/STACK_DECISION.md
- tools/pixel-art/TASK_PLAN.md
- docs/reports/data/PHASE_08.json
- docs/reports/PHASE_08_REPORT.md

Modificados:
- stacks/catalog.json
- docs/WORK_LOG.md
- docs/CHANGELOG.md
- docs/QUALITY_REPORT.md
- docs/reports/LATEST_REPORT.md

## 6. Versiones y dependencias

- CPython 3.13.15, Pillow 13.0.0 (MIT-CMU).
- LibreSprite 1.3, ZIP oficial Windows x86-64, GPL v2.
- Godot 4.7.2.stable.steam.ed1daf0bf.

## 7. Comandos relevantes ejecutados

- `uv pip install --python <venv> --only-binary :all: Pillow==13.0.0`: Dependencia instalada localmente desde PyPI.
- `libresprite -b --version / --help / --save-as`: Versión y ayuda visibles. Exportación sin archivo.
- `sprites.py doctor / render / pack / validate`: Detectó Pillow 13.0.0 y verificó ambos PNG.
- `godot --headless --path <demo> --import`: Código 0. Dos CTEX generados.
- `godot --headless --path <demo> --script res://check_import.gd`: Código 0 y PIXEL_ART_OK.
- `python -m unittest tests.test_hub tests.test_phase_report`: 21 tests OK.
- `python -m py_compile tools/pixel-art/sprites.py; git diff --check; python scripts/hub.py validate`: Pasaron. Verificación de submódulos externos omitida por ausencia.
- `python scripts/hub.py recommend --input <cli-project.json>`: Perfil godot-pixel-art visible para proyectos CLI.

## 8. Resultados reales de pruebas

| Prueba | Estado | Evidencia |
|---|---|---|
| PNG y regeneración | ✅ pasó | Dimensiones y alfa correctos, cuatro celdas distintas, sprite reproducido byte a byte. |
| Entradas inválidas | ✅ pasó | Rechazó RGB, RGBA opaco, celda vacía, tamaño incorrecto y datos que no eran PNG. |
| Godot headless | ✅ pasó | Dos texturas importadas y cargadas con tamaños correctos, alfa y cuatro regiones. PIXEL_ART_OK. |
| Exportación LibreSprite | ❌ falló | Código 1 sin diagnóstico ni archivo incluso con SDL dummy. |

## 9. Evidencia de funcionamiento

- Los PNG y las cuadrículas originales están en tools/pixel-art/demo/.
- El SHA-256 del ZIP coincide con el publicado por la API oficial de GitHub. Valor y enlaces en la guía.

## 10. Riesgos y hallazgos de seguridad

- El CLI procesa archivos locales explícitos y limita cada lado a 4096 píxeles. La demo no usa arte de terceros.
- No se ejecutaron la suite completa ni un escáner externo de dependencias.

## 11. Decisiones técnicas y justificación

- Pillow como flujo probado: Una dependencia Python fijada, edición textual y regeneración determinista.
- Perfil de catálogo opt-in: El flujo se activa por proyecto y no cambia el instalador.

## 12. Consumo de tokens por agente y modelo

No registrado en la evidencia disponible.

## 13. Costos medidos

No registrado en la evidencia disponible.

## 14. Duración de la fase

No medida.

## 15. Problemas encontrados y soluciones

- LibreSprite termina la exportación con código 1: Generación, edición textual y validación mediante Pillow.
- Godot requiere separar el proyecto del editor autocontenido: Subdirectorios separados bajo workspaces. Persistieron diagnósticos de certificados y user://, con importación y carga verificadas.

## 16. Componentes pendientes

- Exportación batch de LibreSprite en este entorno. El flujo Pillow es utilizable.

## 17. Decisiones que requieren autorización

- Publicación o fusión quedan a cargo del mantenedor.

## 18. Commits, Pull Requests y enlaces

**Commits:**
No registrado en la evidencia disponible.

**Pull Requests:**
No registrado en la evidencia disponible.

**Enlaces:**
- https://github.com/LibreSprite/LibreSprite/releases/tag/v1.3
- https://pypi.org/project/pillow/13.0.0/

## 19. Recomendación para la siguiente fase

Reutilizar el flujo local cuando un proyecto Godot solicite recursos pixel art.
