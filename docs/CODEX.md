# Codex CLI en Agent Hub

El lanzador existente en PR 11 usa `scripts/bootstrap.py` y
`scripts/mcp_profiles.py`. El perfil `minimal` inspecciona la configuracion
efectiva, desactiva Apps y plugins y verifica que no haya MCP activos.

Para una sesion independiente del operador, usa
`python scripts/hub.py launch --target RUTA --client codex --mcp-profile minimal`.
Usa `python scripts/hub.py doctor --codex-only` para comprobar prerrequisitos
locales sin iniciar clientes ni consultar servicios.
El instalador entrega `.codex/config.toml` desde `templates/codex/config.toml`.
El comando aplica `workspace-write`, `-a never` y red desactivada para las
herramientas del sandbox. Si un TOML local difiere del gestionado, el
instalador conserva el local y deja la propuesta en `.agent-hub/incoming`
para reconciliacion. El perfil MCP del lanzador se aplica a sesiones iniciadas
mediante el Hub.

El traspaso cooperativo requiere la sesion ChatGPT existente, `minimal`,
`read-only` y `-a never`. Su activacion queda bloqueada segun el ADR 0008.
[Decision sobre delegacion controlada](decisions/0008-controlled-codex-delegation.md).

## Contrato simulado

`scripts/delegation_contract.py` recibe un UUID canonico, objetivo, lista
explicita de rutas relativas, ejecutor Codex, modelo, esfuerzo, presupuesto
en tokens Codex, timeout en segundos y criterios de aceptacion. El resultado
declara estado, codigo de salida cuando existe, resumen, rutas de evidencia y
uso de `turn.completed`. El mensaje final debe ser un objeto JSON con
`task_id`, `summary` y `evidence`. El estado `completed` significa que la
salida cumple el contrato. Opus evalua los criterios sobre la evidencia.

El simulador admite un trabajo a la vez por instancia y rechaza UUID ya
admitidos. Reserva el presupuesto declarado y lo concilia con entrada total
mas salida, contando la entrada cacheada una sola vez. Conserva la reserva
si falta telemetria. El timeout se pasa al proceso simulado. Los tokens
ponderados de Claude, los tokens nativos de Codex y la cuota de ChatGPT son
magnitudes separadas. El simulador carece de CLI y de lanzador de procesos.

## Delegacion cooperativa 11.2

`python scripts/delegation.py run TAREA.json` es el punto de entrada del Hub.
La copia instalada se encuentra en `.agent-hub/bin/delegation.py`. Ejecutar
desde la raiz del proyecto o indicar `--project RUTA` antes del subcomando.
El arranque real esta cerrado hasta la aprobacion de seguridad descrita en el
ADR 0008. La tarea usa los campos de `Task`; JSON representa `paths` y
`acceptance` como listas.

`python scripts/hub.py budget status` muestra los UUID, uso, cargos y reservas
Codex junto a la contabilidad Claude. En proyectos instalados, ejecutar
`python .claude/hooks/model_guard.py --budget status`. Codex reserva en
`codex_budget_per_phase` y concilia entrada total mas salida. El resultado
compacto incluye estado, uso disponible, resumen y referencias de evidencia.

Recuperacion desde la terminal del operador, tras comprobar que el lanzador,
el ejecutor y sus descendientes terminaron:

```powershell
python scripts/delegation.py recover UUID --confirm-stopped --usage INPUT CACHED OUTPUT
python scripts/delegation.py recover UUID --confirm-stopped --charge-reservation
```

Usar la primera forma con evidencia de uso, y la segunda cuando el consumo
permanece desconocido. Ambas mantienen el UUID consumido e impiden reusar la
tarea. El cupo permanece ocupado si se interrumpe el proceso antes de conciliar.
