# Fase 6: integración de Codex CLI

El mantenedor necesita ejecutar trabajo en el hub y sus proyectos con Codex CLI mientras la disponibilidad de Claude es limitada. La integración debe heredar una configuración de proyecto segura, reutilizar las skills portables, conservar los archivos locales, documentar las diferencias de runtime y poder verificarse con una prueba pequeña autenticada mediante ChatGPT.

La fase parte de `dd252ab`, en una rama propia cuyo PR se apila sobre el PR #6. El alcance excluye Agent Memory, OpenViking, configuración global, cambios en los adaptadores Claude y ejecución de Claude Code.
