# Codex CLI en Agent Hub

El lanzador existente en PR 11 usa `scripts/bootstrap.py` y
`scripts/mcp_profiles.py`. El perfil `minimal` inspecciona la configuracion
efectiva, desactiva Apps y plugins y verifica que no haya MCP activos.
El lanzador de PR 7 es interactivo, usa `workspace-write` y ofrece una opcion
DPAPI para GitHub. El traspaso previsto requiere la sesion ChatGPT existente,
`minimal`, `read-only` y `-a never`. Su activacion queda bloqueada segun
[el ADR 0008](decisions/0008-controlled-codex-delegation.md).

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
