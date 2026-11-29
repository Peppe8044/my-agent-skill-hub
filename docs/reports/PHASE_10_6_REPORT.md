# Reporte de fase 10.6: Herencia permanente

Documento sintético generado de forma determinista. No incluye registros completos.

## 1. Número de fase y objetivo

Fase 10.6: Herencia permanente

Objetivo: Verificar que install, new, bootstrap y update transfieren las optimizaciones del Hub a proyectos sinteticos.

## 2. Resumen ejecutivo

- Los cuatro comandos pasaron la validacion sintetica. Se conservaron personalizaciones, presupuesto y continuidad. No se detectaron defectos de herencia.
- Pasaron 168 pruebas. Configuracion de clientes verificada con archivos y simulaciones. Sesiones reales, MCP remoto y consumo sin medir. Piloto A/B suspendido.

## 3. Estado inicial y estado final

**Estado inicial:**
- PR 11, feat/token-optimization, base a253a9d. CI previo aprobado segun el mantenedor.

**Estado final:**
- Validacion local completada sin cambios de implementacion.

## 4. Componentes implementados

No registrado en la evidencia disponible.

## 5. Archivos creados y modificados

Creados:
No registrado en la evidencia disponible.

Modificados:
- docs/PROJECT_BRIEF.md
- docs/TASK_PLAN.md
- docs/WORK_LOG.md
- docs/QUALITY_REPORT.md
- docs/reports/LATEST_REPORT.md

## 6. Versiones y dependencias

No registrado en la evidencia disponible.

## 7. Comandos relevantes ejecutados

- `python -m unittest discover -s tests -v`: 0, 168 pruebas.
- `python scripts/hub.py validate`: 0, 30 agentes y 43 skills. Hashes externos y ECC omitidos por submodulos ausentes.
- `python scripts/hub.py check-docs --base origin/main`: 0. Compara commits del PR, omite el arbol de trabajo.

## 8. Resultados reales de pruebas

| Prueba | Estado | Evidencia |
|---|---|---|
| CLI en tres proyectos temporales | ✅ pasó | install y bootstrap --no-fetch, new --kind cli. Verificacion de integridad, 30 agentes, 43 skills propias por cliente, maximo tres precargas, AGENTS.md y CLAUDE.md identicos al Hub y token_usage.py instalado. Perfil minimal y politica Opus/1 ejecutor comprobados. |
| Preservacion e idempotencia | ✅ pasó | Hashes de archivos gestionados iguales tras repetir install y bootstrap. update a github y repetido sin selector conserva perfil, nota local de CLAUDE.md y presupuesto de fase de 41000. |
| Continuidad | ✅ pasó | new --mcp-profile development. Ejecutable instalado phase_report.py: render, latest y check. update conserva LATEST_REPORT.md byte por byte y el perfil development. |
| Hooks y clientes en la suite | ✅ pasó | test_inheritance ejecuta model_guard instalado con entradas sinteticas. test_own_hooks, test_token_usage y test_model_guard ejercitan seguridad, contador y presupuesto. test_mcp_profiles simula configuracion de lanzamiento para ambos clientes. Los seis perfiles se resolvieron desde el registro. |

## 9. Evidencia de funcionamiento

No registrado en la evidencia disponible.

## 10. Riesgos y hallazgos de seguridad

- Las pruebas directas de hooks prueban sus decisiones sobre entradas sinteticas. El disparo de hooks por Claude y el entorno efectivo de Codex quedan sin verificar. MCP remoto y autenticacion quedan sin verificar.

## 11. Decisiones técnicas y justificación

- Contener el alcance en pruebas deterministas: Sin metrica de consumo del orquestador y con el piloto suspendido.

## 12. Consumo de tokens por agente y modelo

No registrado en la evidencia disponible.

## 13. Costos medidos

No registrado en la evidencia disponible.

## 14. Duración de la fase

No registrado en la evidencia disponible.

## 15. Problemas encontrados y soluciones

No registrado en la evidencia disponible.

## 16. Componentes pendientes

- Consumo principal sin cache mas salida: no medido. Cero ejecutores.
- Repetir check-docs tras el commit para incluir esta entrega.

## 17. Decisiones que requieren autorización

No registrado en la evidencia disponible.

## 18. Commits, Pull Requests y enlaces

**Commits:**
No registrado en la evidencia disponible.

**Pull Requests:**
No registrado en la evidencia disponible.

**Enlaces:**
No registrado en la evidencia disponible.

## 19. Recomendación para la siguiente fase

Entregar la evidencia al mantenedor. Piloto A/B suspendido. Fase 11 sin iniciar.
