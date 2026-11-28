# Codex CLI en Agent Hub

## Inicio

Desde la raíz del hub o de un proyecto instalado, ejecuta `codex --version`, `codex login status` y `codex`. La fase 6 se verificó con Codex CLI 0.172.0 y autenticación de ChatGPT. Si tienes que autenticarte, usa `codex login` y elige ChatGPT. Revisa el contenido del repositorio antes de aceptar la confianza del proyecto en la CLI.

`.codex/config.toml` usa solo lectura y limita los agentes nativos a un hilo con profundidad máxima de uno. Para una sesión de edición autorizada, usa `codex --sandbox workspace-write`. Git, el sandbox y las aprobaciones del runtime siguen controlando el acceso efectivo. Trabaja con una sola sesión principal.

`install`, `new`, `bootstrap` y `update` entregan la configuración mediante el manifiesto existente. Si el destino ya tiene un TOML con cambios locales, el instalador preserva sus bytes y deja la propuesta en `.agent-hub/incoming/.codex/config.toml`. Para instalar sin obtener submódulos ni consultar el runtime de Claude, ejecuta `python scripts/hub.py install --target <proyecto> --no-fetch --no-runtime-mcp-scan`. `bootstrap` admite los mismos dos flags y `update` omite ambas operaciones por defecto.

## Skills y límites

- Usa `/skills` o escribe `$context-budget` para seleccionar una skill. Codex descubre el formato Agent Skills en `.agents/skills`. El hub contiene 43 skills propias y las dos skills de optimización de ECC.
- `context-budget` remite a `/status` para consumo de contexto y límites visibles de la cuenta. `/statusline` permite mostrar estadísticas en la barra de estado. Para el saldo semanal consulta el indicador de la cuenta cuando aparezca.
- Aplica la parte manual de `strategic-compact` con `/compact` tras verificar un hito y guardar el traspaso. Su automatización ECC depende de hooks y transcripciones de Claude.
- Aplica la parte portable de `token-budget`: lecturas acotadas, una ejecución por defecto y evidencia real. El JSONL de `codex exec --json` expone el uso de su turno en `turn.completed.usage`. Consigna el caché con sus campos originales. El uso del turno y la cuota semanal miden cosas distintas.
- Las demás skills se descubren por su metadato. Su procedimiento puede requerir herramientas, credenciales o runtimes adicionales. El perfil `core` incluye las propias, entre ellas `token-budget`. El perfil `full` puede instalar las skills externas de optimización cuando la fuente aprobada está disponible.

## Compatibilidad

| Componente del hub | Comportamiento en Codex |
| --- | --- |
| `AGENTS.md` y reglas compartidas | Instrucciones del proyecto. Las aprobaciones y el sandbox son controles de Codex. |
| `agents/` y `.claude/agents/` | Los roles se pueden usar como referencia para asignar una tarea. Los 30 adaptadores Markdown de Claude requieren una adaptación explícita al formato TOML de agentes de Codex. |
| `MODEL_POLICY.json`, `model_guard`, `usage_tracker`, hooks ECC y `hub.py launch` | Integrados con Claude. Codex aplica la configuración de su proyecto y publica su propia telemetría. |
| ClickUp y GitHub MCP | Los endpoints HTTP del registro son candidatos al transporte HTTP de Codex con autenticación propia. Para comprobar qué está activo en tu CLI, usa `codex mcp list` o `/mcp`. `.mcp.json` pertenece a Claude. Cada servidor que se necesite en Codex requiere configuración nativa revisada y una llamada de prueba, incluso si aparece conectado en otra aplicación. |
| Agent Memory y OpenViking | Servicios independientes. La configuración nativa de esta fase no incluye conexiones a ellos. |

## Traspaso futuro desde Claude

Tras autorización explícita, un orquestador puede entregar una tarea acotada a un proceso local de Codex. El artefacto de entrada debe indicar objetivo, archivos permitidos, criterio de aceptación y cuándo detenerse. El lanzador debe pasar los argumentos como lista, enviar el texto por stdin y comprobar el código de salida y el evento final. Empieza con una tarea de solo lectura, una única ejecución y las reglas vigentes del equipo.

```powershell
Get-Content -Raw -Encoding UTF8 .\tarea-codex.md |
  codex exec -C . --sandbox read-only --ephemeral --strict-config --json -
```

Comprueba el login de ChatGPT y usa un entorno sin claves de API. Conserva solo el resumen, el estado final y los campos de uso necesarios. Revisa cualquier salida antes de volver a introducirla en el contexto del orquestador. Este contrato se documentó para una futura integración con Claude. En fase 6 se probó el lado Codex de forma directa.

Referencias oficiales: [configuración](https://learn.chatgpt.com/docs/config-file/config-reference), [modo no interactivo](https://learn.chatgpt.com/docs/non-interactive-mode), [comandos interactivos](https://learn.chatgpt.com/docs/developer-commands?surface=cli).
