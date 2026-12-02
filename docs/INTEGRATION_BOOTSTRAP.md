# Integration lifecycle

Las instalaciones nuevas usan el paquete `core` y el perfil MCP `minimal`. Los dos perfiles son independientes. `install`, `new` y `bootstrap` aceptan `--profile full` y `--mcp-profile`. Para descargar submódulos en una instalación `full`, usa `--fetch` con `install` o `bootstrap`. `--no-fetch` sigue disponible y `new` usa el checkout local. `bootstrap --probe-memory` habilita el sondeo de salud de Agent Memory.

`update` conserva el paquete instalado y acepta `--mcp-profile` para cambiar el perfil de sesión guardado. `install` y `bootstrap` sin selección de paquete también conservan el paquete existente. Si falta el perfil MCP, se guarda `minimal`. Si falta el paquete o es desconocido, revisa el manifiesto antes de actualizar o lanzar. Tras verificar qué paquete corresponde, puedes seleccionarlo explícitamente en `install` o `bootstrap`. El perfil indicado en `launch` solo afecta esa sesión.

| Perfil | Capacidades |
|---|---|
| `minimal` | Archivos, terminal y Git local por terminal |
| `development` | Minimal y documentación técnica mediante OpenAI Developer Docs |
| `github` | Development y GitHub MCP |
| `management` | Minimal, ClickUp MCP y skills de gestión del hub |
| `gamedev` | Development y flujos locales de Godot CLI y pixel art mediante el terminal y las skills del hub. Requiere binarios locales para esos flujos |
| `full` | Integraciones MCP autorizadas en el registro y capacidades locales |

```powershell
python scripts/hub.py install --target PATH --mcp-profile development
python scripts/hub.py bootstrap --target PATH --profile full --fetch
python scripts/hub.py new --name mi-juego --kind godot --profile full
python scripts/hub.py launch --target PATH --mcp-profile github
python scripts/hub.py launch --target PATH --client codex --mcp-profile management
python scripts/hub.py update --target PATH --mcp-profile minimal
```

- **Claude Code.** El launcher carga una configuración temporal con `--strict-mcp-config` y desactiva los conectores de claude.ai con `ENABLE_CLAUDEAI_MCP_SERVERS=false`. Reutiliza configuraciones HTTP de proyecto que apunten al endpoint registrado. Las políticas de MCP administradas tienen precedencia. La verificación de esta fase usó llamadas simuladas. [Referencia de Claude CLI](https://code.claude.com/docs/en/cli-reference)
- **Codex CLI.** El launcher desactiva Apps y plugins para evitar duplicidades con MCP. Reusa un servidor configurado y habilitado que coincida con el endpoint del registro y desactiva el resto para la sesión. Compara el inventario efectivo antes de abrir Codex y detiene el lanzamiento si no coincide. La fase 12.4 verificó esta selección con inventarios simulados. [Referencia de configuración de Codex](https://developers.openai.com/codex/config-reference)
- **Compatibilidad.** El acceso directo al cliente usa sus propias reglas. Las herramientas nativas y las integraciones que administra el host de Codex Apps, IDE o escritorio dependen de ese host. Una sesión gestionada puede requerir autenticar el MCP seleccionado aunque la App correspondiente tenga una cuenta vinculada.
- **Instalación y configuración previa.** Se preservan los servidores existentes en disco al cambiar de perfil. Para el paquete y perfil MCP `full`, el instalador conserva la declaración compatible de GitHub y ClickUp con deduplicación de ADR 0004. El sondeo heredado de Claude es optativo con `--runtime-mcp-scan` en ese caso.

External skill activation is deny-by-default until a reviewed registry entry supplies name, repository, relative path and exact commit. All tracked files in that skill directory are copied, not just SKILL.md. Use the original skill name; conflicts with hub skills must be resolved before approval. Review licenses, scripts and prompt content before approving. Do not approve unreviewed hooks or offensive capabilities.

## Runtime setup (local only)
- Agent Memory: review the pinned source and npm package version/integrity, then follow its Windows or WSL2 setup guide. Choose keyless or a local embedding provider, isolated data directory and project-only capture. Do not import global session history. Check localhost:3111/agentmemory/health and save/retrieve a synthetic probe across restart.
- OpenViking: select provider, embedding/VLM, dedicated storage and credentials outside Git; use Windows desktop or WSL2/local server per upstream. Bind to loopback and verify isolated indexing and retrieval. Do not run the global curl installer automatically.
- ECC: review package integrity and plugin hooks; official guided CLI supports project/local scope, standard hooks and dry-run. Do not stack manual and plugin installation. Before activation check every agent/model route and hook conflict; do not enable if it bypasses the hub policy.
- REA: isolated authorized analysis only; no default runtime installation.
- Diagram Design, scientific and defensive cybersecurity skills: review pinned skill directories and add exact approvals to registry.
- Harness Engineering: reference catalog, not a server.

Run python scripts/hub.py integrations --target PATH for local prerequisite and checkout status. Runtime is not considered healthy until a real MCP handshake, authenticated tool call and applicable service probe pass. No model execution or service health is asserted by static checks.

## Revisión instalada y recuperación

La instalación o actualización escribe `hub_revision.commit` a partir de
`HEAD` y `hub_revision.state` como `clean`, `modified` o `unverified`.
La condición de trabajo incluye cambios rastreados, archivos sin seguimiento
y entradas ignoradas que puedan afectar insumos de la instalación. Un SHA
con estado `modified` identifica la base y el proyecto queda bloqueado para
launch hasta actualizar desde un checkout limpio y verificable.

En un proyecto instalado, launch compara la revisión y exige integridad de los
archivos gestionados y reconciliación de `.agent-hub/incoming`. La revisión
ausente o distinta requiere ejecutar `python scripts/hub.py update --target PATH`
desde la revisión limpia elegida. La operación migra el manifiesto sin cambiar
el paquete conocido, el perfil MCP guardado ni los ajustes válidos del usuario.
Para manifiestos con paquete desconocido, verificar la instalación y proceder
con una selección explícita en install. Launch del Hub central valida su propio
checkout limpio, toma su configuración local y usa minimal por defecto. El
Hub central carece de manifiesto de instalación.

Rollback valida de antemano metadatos, rutas y hashes de la copia. Conserva
cambios posteriores del usuario y rechaza manifiestos alterados. Los respaldos
del esquema anterior requieren revisión manual. Si queda
`.agent-hub/installation-pending`, detener operaciones, conservar el estado,
identificar el respaldo indicado por la marca y reconciliar los archivos
afectados con sus hashes. Si no hay respaldo completo, utilizar una copia
conocida del proyecto. Retirar la marca únicamente al concluir la
recuperación manual y verificar la instalación. La recuperación en proceso
restaura bytes de archivos. Pueden quedar directorios vacíos y respaldos.
La operación presupone que el operador evita ediciones concurrentes.

El preflight de Codex comprueba nombres habilitados, transporte HTTP
streamable y endpoints aprobados. Respeta servidores deshabilitados y exige
un inventario efectivo sin servidores activos para minimal. La cobertura
actual se limita a pruebas sintéticas de la configuración.
