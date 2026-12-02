# Decision de stack y procedencia de la fase 12.1

El alcance aprobado por el mantenedor para Dungeon Architect pide Godot CLI,
la toolchain de PR 9 y Codex independiente sobre PR 11. Python sigue siendo el
runtime del Hub y permite reutilizar el instalador y su tratamiento de archivos
locales y backups. Elegir el tipo `godot` declara la necesidad de Pixel Art. Un
`project.godot` en la raiz permite reconocer proyectos existentes. El perfil MCP
se elige por separado y su valor por defecto es `minimal`.

| Opcion | Decision y consecuencia |
| --- | --- |
| Godot headless local | Adoptado. Usa un binario existente y ejecuta la prueba de importacion con el demo aislado. |
| Puente Godot MCP | PR 8 cerro la evaluacion por permisos de escritura y ejecucion. Su adopcion ampliaria los permisos y las dependencias. |
| Pixel Art con Python y Pillow | Adoptado. Conserva el pin y el CLI reproducible de PR 9. Los editores quedan como opciones locales. |
| Solo edicion grafica | Util como complemento. PR 9 registro fallos de exportacion automatizada con LibreSprite en Windows. |
| Lanzador propio de PR 7 con DPAPI | Se reutiliza el lanzador independiente de PR 11 con una plantilla segura y diagnostico local adaptados de PR 7. La gestion de credenciales y apertura de MCP de PR 7 quedan fuera del alcance aprobado. |

## Procedencia

Se inventariaron las rutas modificadas de cada referencia local mediante
`git merge-base origin/main <ref>` y `git diff --name-status <base>...<ref>`.
El PR 7 arrastra cambios de otras fases. Se revisaron por separado sus cambios
de Codex y los solapamientos con PR 11.

| Fuente | Archivos y tratamiento |
| --- | --- |
| PR 7, `7e4c516265416e325878332051710f02cd7e0b0b` | `templates/codex/config.toml` e instalacion en `scripts/project_install.py`: se adaptan aprobaciones, sandbox y limite de agentes. Se desactiva red, Apps y plugins. |
| PR 7, `d9ffda8058cf1e0e1a128dcb6c68c45fd8db42de` | `scripts/doctor.py` y `scripts/hub.py`: se adapta `--codex-only` para verificar prerrequisitos sin sondeos. Los argumentos seguros de `scripts/launch_codex.py` se aplican sobre `scripts/bootstrap.py` de PR 11. |
| PR 7, `06b8d2460a92fea8b016ad5039bf4dcf32986ef3` y `16c6c4b40ce6abbc1b8a47738a2e5aecc2ac72f7` | Se conserva la configuracion MCP de PR 11. Las integraciones antiguas, DPAPI y la recuperacion con red activa quedan en su rama de procedencia. |
| PR 8, `73a6d69584e7c0f16668b79484cf3f4449ff44b5` y `357bdea6eb9621bc9c684e33f050141daef91cac` | `docs/GODOT_MCP_REVIEW.md` conserva la revision original. La decision final de usar CLI procede de `docs/reports/PHASE_07_1_REPORT.md` en `357bdea`. |
| PR 9, `bfd6cc02f411da76eef6ef552d788b005b170da0` | `tools/pixel-art/` procede de ese commit. Se adapta el README al manifiesto y la ficha `godot-pixel-art` de `stacks/catalog.json` al nuevo tipo. Las pruebas de herencia son locales a 12.1. |
| PR 11, `f6d528f6331e2eff2b05b18e0b8dd71283c515e7` | Base de instalacion, presupuesto, hooks, perfiles MCP y frontera de delegacion. El formato, los JSON y los reportes historicos de la base se conservan. Los reportes originales de PR 7, 8 y 9 se pueden consultar en sus referencias. |

La configuracion local del workspace del Hub esta protegida por el sandbox.
La plantilla se guarda bajo `templates/codex/` y se instala en los proyectos
destino. El lanzador independiente aplica sus opciones tambien sobre el Hub.
