# Fase 6: integración de Codex CLI

El mantenedor necesita ejecutar trabajo en el hub y sus proyectos con Codex CLI mientras la disponibilidad de Claude es limitada. La integración debe heredar una configuración de proyecto segura, reutilizar las skills portables, conservar los archivos locales, documentar las diferencias de runtime y poder verificarse con una prueba pequeña autenticada mediante ChatGPT.

La fase parte de `dd252ab`, en una rama propia cuyo PR se apila sobre el PR #6. El alcance excluye Agent Memory, OpenViking, configuración global, cambios en los adaptadores Claude y ejecución de Claude Code.

## Fase 6.1

El mantenedor necesita editar de forma autónoma dentro de proyectos de confianza y cerrar la validación del PR #7. La entrega permite escritura en el workspace con red y sin aprobaciones interactivas, mantiene un hilo y un nivel de agentes, conserva configuraciones personalizadas y restaura las pruebas reales del presupuesto. Las pruebas de MCP deben distinguir el conector de la sesión y el transporte nativo de Codex CLI. Se mantiene la revisión pendiente de ambos PR.

## Fase 6.2

Habilitar GitHub, ClickUp y Context7 en Codex para proyectos de perfil `full`, y activar Agent Memory localmente a petición explícita. La aceptación requiere una lectura nativa por integración disponible, una parada verificada del motor real y supervivencia de un proceso ajeno que use el puerto. La corrección del presupuesto se aplica al PR #6 y la instalación nativa al PR #7.
# Cierre de la fase 6.3

Los mantenedores de Codex usan GitHub mediante `codex_apps` por defecto. El modo Windows alternativo permite usar un PAT DPAPI ya existente y requiere activación explícita. La entrega conserva las integraciones de Claude y exige CI y evidencia de parada segura de Agent Memory antes de fusionar.

## Fase 6.4

Consolidar el cierre desde el clon limpio de PR #7. El mantenedor necesita evidencia verificable de la parada, revisión independiente antes de fusionar, y una vía de recuperación que conserve archivos locales, parches y runtime compilado del original. El alcance es documental y de revisión estática, con evidencia funcional previa y sin cambios al original.
