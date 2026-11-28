# Codex CLI en Agent Hub

## Inicio

Desde la raíz del hub o de un proyecto instalado, ejecuta `codex --version`, `codex login status` y `codex`. La fase 6 se verificó con Codex CLI 0.172.0 y autenticación de ChatGPT. Si tienes que autenticarte, usa `codex login` y elige ChatGPT. Revisa el contenido del repositorio antes de aceptar la confianza del proyecto en la CLI.

La plantilla `templates/codex/config.toml` entrega `workspace-write`, `approval_policy = "never"`, acceso de red para ese sandbox y un hilo de agentes con profundidad máxima de uno. En este checkout, el sandbox de la sesión impidió aplicar esos valores a `.codex/config.toml` del hub. Para sincronizarlo desde una sesión con escritura sobre esa ruta, revisa el diff y copia la plantilla. Los permisos administrados del runtime determinan el acceso efectivo.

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
| ClickUp, GitHub y Context7 | Transporte MCP HTTP nativo en Codex para proyectos de perfil `full`. Usa `/mcp` en una sesión del proyecto confiable. `.mcp.json` corresponde a Claude. |
| Agent Memory | Activación local explícita mediante `memory configure-codex`. |

### Configuración nativa de MCP

En un proyecto de confianza, registra únicamente los servidores que se usarán. Estas entradas se pueden añadir al TOML del proyecto tras revisar el alcance y el método de autenticación:

```toml
[mcp_servers.github]
url = "https://api.githubcopilot.com/mcp/"
bearer_token_env_var = "GITHUB_PAT_TOKEN"
http_headers = { "X-MCP-Readonly" = "true" }

[mcp_servers.clickup]
url = "https://mcp.clickup.com/mcp"

[mcp_servers.context7]
url = "https://mcp.context7.com/mcp"
```

El perfil `full` instala las entradas nativas de GitHub, ClickUp y Context7. El perfil `core` instala los valores base. Si el TOML contiene cambios locales, revisa `.agent-hub/incoming/.codex/config.toml` y conserva una entrada por servicio, también si tu configuración personal usa otro nombre para el mismo endpoint.

- Exporta `GITHUB_PAT_TOKEN` en el entorno que inicia Codex. Dale acceso de lectura al repositorio autorizado. La configuración del Hub solicita el modo de solo lectura con `X-MCP-Readonly`.
- Ejecuta `codex -c 'mcp_servers.clickup.url=https://mcp.clickup.com/mcp' mcp login clickup` y autoriza el workspace en el navegador. El override registra el endpoint para esa invocación.
- Context7 permite consultar documentación pública de forma anónima en `https://mcp.context7.com/mcp`.

Comprueba el registro con `/mcp` en una sesión nueva del proyecto. Para verificar acceso, lee el estado de un PR autorizado, la jerarquía de ClickUp a profundidad cero y la documentación de `pathlib`.

Fuentes oficiales. [Codex MCP](https://developers.openai.com/codex/mcp), [GitHub MCP](https://github.com/github/github-mcp-server/blob/main/docs/remote-server.md), [ClickUp MCP](https://developer.clickup.com/docs/connect-an-ai-assistant-to-clickups-mcp-server), [Context7](https://github.com/upstash/context7/blob/master/docs/resources/all-clients.mdx).

### Agent Memory bajo demanda

Ejecuta `python scripts/hub.py memory configure-codex --target PROYECTO` y luego `python scripts/hub.py memory start --target PROYECTO`. Abre Codex en el proyecto confiable tras comprobar `memory status`. La configuración contiene rutas absolutas locales. Si el TOML está versionado, conserva la entrada fuera de los commits. La sesión puede guardar o recuperar recuerdos mediante llamadas explícitas, sin hooks de captura.

Cierra la instancia con `python scripts/hub.py memory stop --target PROYECTO`. Una parada incompleta conserva el estado y devuelve un código de error. Las instalaciones con un runtime anterior requieren reconciliación manual antes de arrancar la instancia aislada.

## Traspaso futuro desde Claude

Tras autorización explícita, un orquestador puede entregar una tarea acotada a un proceso local de Codex. El artefacto de entrada debe indicar objetivo, archivos permitidos, criterio de aceptación y cuándo detenerse. El lanzador debe pasar los argumentos como lista, enviar el texto por stdin y comprobar el código de salida y el evento final. Empieza con una tarea de solo lectura, una única ejecución y las reglas vigentes del equipo.

```powershell
Get-Content -Raw -Encoding UTF8 .\tarea-codex.md |
  codex -a never exec -C . --sandbox read-only --ephemeral --strict-config --json -
```

Comprueba el login de ChatGPT y usa un entorno sin claves de API. Conserva solo el resumen, el estado final y los campos de uso necesarios. Revisa cualquier salida antes de volver a introducirla en el contexto del orquestador. Este contrato se documentó para una futura integración con Claude. En fase 6 se probó el lado Codex de forma directa.

En un futuro lanzador, usa como directorio el proyecto revisado y un límite de tiempo explícito. Acepta la entrega cuando el proceso sale con código cero y emite `turn.completed`. Si falla la autenticación, vence el plazo o el alcance requiere una operación externa, detén el traspaso y devuelve el motivo. El primer traspaso requiere una autorización explícita. La fase 6.1 comprobó las opciones en la ayuda local de la CLI.

Referencias oficiales: [configuración](https://learn.chatgpt.com/docs/config-file/config-reference), [modo no interactivo](https://learn.chatgpt.com/docs/non-interactive-mode), [comandos interactivos](https://learn.chatgpt.com/docs/developer-commands?surface=cli).
