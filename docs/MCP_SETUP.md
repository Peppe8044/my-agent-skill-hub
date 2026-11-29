# Autenticación MCP en Codex

| Integración | Autenticación y alcance |
| --- | --- |
| GitHub mediante `codex_apps` | Conecta la aplicación GitHub en Codex y selecciona una sesión con acceso al repositorio. Es la vía preferente para repositorios, issues y PR. |
| GitHub MCP independiente | Alternativa de lectura con PAT existente. En Windows, el lanzador usa el archivo DPAPI del usuario actual en `%LOCALAPPDATA%\AgentHub\credentials\github-pat.enc`, o una ruta explícita con `--credential-path`. |
| Context7 | Usa la integración disponible en la sesión o el transporte HTTP del perfil `full`. La lectura de Godot ya se verificó en la sesión conectada. |
| ClickUp | Autoriza OAuth con la cuenta que tiene acceso al espacio personal del videojuego. El inicio de sesión ya se verificó. Las consultas a un espacio deben usar su identificador y el del workspace autorizado. |

Ejecuta desde un proyecto de confianza en Windows.

```powershell
python scripts/launch_codex.py
python scripts/launch_codex.py --standalone-github
python scripts/hub.py doctor --codex-only
python scripts/hub.py doctor --codex-only --standalone-github
```

En proyectos instalados, el lanzador está en `.agent-hub/bin/launch_codex.py`. El perfil `full` deja el servidor independiente deshabilitado por defecto. Usa el modo alternativo en una sesión que necesite el servidor independiente. El lanzador fija el endpoint oficial y la cabecera de solo lectura. Solo el modo explícito lee el archivo cifrado. Codex recibe el PAT por el entorno del proceso hijo. Usa un PAT existente con permisos de lectura, ya que la cabecera de solo lectura también depende del servidor.

`doctor` comprueba la presencia del lanzador y de Codex. En modo independiente comprueba únicamente la presencia del archivo DPAPI predeterminado. En Windows también prueba si CIM identifica su propio proceso para diagnosticar el requisito de parada segura de Agent Memory.

Para una instalación anterior con TOML personalizado, revisa la propuesta en `.agent-hub/incoming/.codex/config.toml` y aplica `enabled = false` al servidor independiente. Si lo registraste con otro nombre en una configuración personal, mantén deshabilitada esa entrada al usar la aplicación GitHub.
