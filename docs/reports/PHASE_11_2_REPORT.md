# Reporte de fase 11.2: Delegacion cooperativa controlada

Documento sintético generado de forma determinista. No incluye registros completos.

## 1. Número de fase y objetivo

Fase 11.2: Delegacion cooperativa controlada

Objetivo: Integrar la admision cooperativa Codex en la herencia del Hub con cupos compartidos, presupuestos separados y arranque real cerrado.

## 2. Resumen ejecutivo

- Ledger persistente bajo bloqueo compartido con Claude. Conciliacion por UUID y recuperacion explicita.
- Lanzador heredado con compuerta de codigo cerrada. Verificacion con procesos sinteticos.

## 3. Estado inicial y estado final

**Estado inicial:**
- Base 414f49f de PR 11. Contrato y simulador en memoria.

**Estado final:**
- Reserva y uso Codex persistentes por fase. UUID conservados al cambiar de fase. Control cooperativo documentado en ADR 0008.

## 4. Componentes implementados

- Hook Agent/Task, bloqueo atomico existente y lanzador de delegacion.
- Perfil minimal, preflight de login ChatGPT previsto y contrato JSONL.
- Instalador gestionado, politica Codex ajustable y reportes deterministas.

## 5. Archivos creados y modificados

Creados:
No registrado en la evidencia disponible.

Modificados:
- .claude/hooks/model_guard.py
- .claude/hooks/token_usage.py
- MODEL_POLICY.json
- scripts/delegation_contract.py
- scripts/model_policy.py
- scripts/project_install.py
- tests/test_inheritance.py
- registry/HOOK_REGISTRY.json
- docs/HOOK_SECURITY_REPORT.md
- docs/ARCHITECTURE.md
- docs/GOVERNANCE.md
- docs/CODEX.md
- docs/CHANGELOG.md
- docs/PROJECT_BRIEF.md
- docs/TASK_PLAN.md
- docs/WORK_LOG.md
- docs/QUALITY_REPORT.md
- docs/SECURITY_REVIEW.md
- docs/decisions/0008-controlled-codex-delegation.md
- docs/reports/LATEST_REPORT.md

## 6. Versiones y dependencias

- Base Git 414f49f. Python 3.13.15 en Windows.

## 7. Comandos relevantes ejecutados

- `python -m unittest tests.test_delegation tests.test_delegation_contract -q`: Salida 0. 12 pruebas.
- `python scripts/hub.py validate`: Salida 0. Omitidos hashes externos y ECC por submodulos sin inicializar.
- `git diff --check`: Salida 0.
- `python -m unittest discover -s tests -v`: Salida 0. 180 pruebas en 99.778 s.
- `python scripts/hub.py report render --data docs/reports/data/PHASE_11_2.json`: Salida 0. Reporte determinista.
- `python scripts/hub.py report latest`: Salida 0. Indice actualizado a 11.2.
- `python scripts/hub.py report check`: Salida 0.
- `python scripts/hub.py check-docs --base origin/main`: Salida 0. Commits hasta HEAD.

## 8. Resultados reales de pruebas

| Prueba | Estado | Evidencia |
|---|---|---|
| Delegacion sintetica | ✅ pasó | Procesos concurrentes, ledger persistente, duplicados, cupos cruzados, presupuesto, timeout, cancelacion y recuperacion. |
| Herencia | ✅ pasó | Lanzador instalado y cerrado por defecto, verificacion de integridad y migracion de la politica. |
| Runtime real | ⏳ pendiente | Sin llamados a Codex o Claude ni inferencia de ejecutores. Activacion pendiente de revision. |

## 9. Evidencia de funcionamiento

- Caso sintetico con 15 de entrada total, 5 cacheados, 10 sin cache y 7 de salida. Cargo 22 sin sumar razonamiento.
- Caida del lanzador conserva la reserva y bloquea nueva admision y cambio de fase hasta recuperar.
- Orquestador de esta sesion, entrada sin cache mas salida: no medido. Ejecutores reales: cero invocaciones.

## 10. Riesgos y hallazgos de seguridad

- La admision cooperativa abarca las delegaciones del Hub. Los procesos externos y el acceso del mismo usuario quedan fuera.
- Las referencias de evidencia no constituyen aislamiento. Sandbox, red, autenticacion y arbol de procesos requieren revision en el binario objetivo.
- La reserva es un limite de admision. El uso final puede superar la reserva.

## 11. Decisiones técnicas y justificación

- Reusar Python, ledger y bloqueo: Comparte cupo con el hook existente sin broker ni dependencias nuevas.
- Mantener presupuestos independientes: Tokens ponderados Claude, tokens nativos Codex y cuota son unidades distintas.
- Cerrar el arranque en codigo: Cualquier activacion requiere un cambio revisado y aprobacion explicita.

## 12. Consumo de tokens por agente y modelo

No registrado en la evidencia disponible.

## 13. Costos medidos

No registrado en la evidencia disponible.

## 14. Duración de la fase

Suite completa: 99.778 s. Duracion total de fase: no medida.

## 15. Problemas encontrados y soluciones

No registrado en la evidencia disponible.

## 16. Componentes pendientes

- Mantenedor: revisar seguridad del runtime objetivo y aprobar explicitamente antes de activar.
- Duracion total y consumo real del orquestador: no medidos.

## 17. Decisiones que requieren autorización

- Alcance 11.2: implementacion cooperativa y verificacion sintetica. Sin autorizacion de activacion real.

## 18. Commits, Pull Requests y enlaces

**Commits:**
- 414f49f (base)

**Pull Requests:**
- PR 11 (base, sin fusion)

**Enlaces:**
No registrado en la evidencia disponible.

## 19. Recomendación para la siguiente fase

Entregar cambios y comandos de commit. Ninguna fase posterior iniciada.
