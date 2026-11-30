# Reporte de fase 11.3.1: Revision de seguridad del lanzador

Documento sintético generado de forma determinista. No incluye registros completos.

## 1. Número de fase y objetivo

Fase 11.3.1: Revision de seguridad del lanzador

Objetivo: Preparar la delegacion cooperativa para revision independiente, con la compuerta real cerrada.

## 2. Resumen ejecutivo

- Job Object Windows y pipes acotados, con verificacion sintetica de timeout, cancelacion y exceso de salida.
- El aislamiento de credenciales, la configuracion efectiva y la red de herramientas del runtime objetivo bloquean la activacion.

## 3. Estado inicial y estado final

**Estado inicial:**
- Base Git 2b53d64, PR 11. La fase 11.2 terminaba el hijo directo y limitaba stdout despues de almacenarlo en disco.

**Estado final:**
- El lanzador conserva la reserva ante fallos sin telemetria. El lector compartido valida saldos y rechaza claves duplicadas. REAL_LAUNCH_APPROVED = False.

## 4. Componentes implementados

- Job Object nativo y grupo POSIX, transporte acotado, preflight de Codex y ledger compartido con Claude.
- Render y seleccion determinista de reportes con identificadores de tres niveles.

## 5. Archivos creados y modificados

Creados:
No registrado en la evidencia disponible.

Modificados:
- .claude/hooks/model_guard.py
- registry/HOOK_REGISTRY.json
- docs/HOOK_SECURITY_REPORT.md
- scripts/delegation.py
- scripts/delegation_contract.py
- scripts/mcp_profiles.py
- tests/test_delegation.py
- docs/CHANGELOG.md
- docs/SECURITY_REVIEW.md
- docs/QUALITY_REPORT.md
- docs/PROJECT_BRIEF.md
- docs/TASK_PLAN.md
- docs/WORK_LOG.md
- docs/reports/LATEST_REPORT.md
- docs/decisions/0008-controlled-codex-delegation.md
- scripts/phase_report.py
- tests/test_phase_report.py

## 6. Versiones y dependencias

- Base Git 2b53d64. Python 3.13.15 en Windows. Codex CLI objetivo 0.172.0 revisado en codigo fuente versionado.

## 7. Comandos relevantes ejecutados

- `python -m unittest tests.test_delegation tests.test_delegation_contract tests.test_mcp_profiles tests.test_model_guard tests.test_token_usage -q`: Salida 0. 46 pruebas en 85.080 s.
- `python -m unittest discover -s tests -q`: Salida 0. 184 pruebas en 322.057 s sobre la version final.
- `Actualizacion localizada del SHA-256 mediante hooks_manager._sha`: Conservo las entradas ECC versionadas. La regeneracion completa omitia ECC en este checkout.
- `python scripts/hub.py validate`: Salida 0 con el hash localizado. Submodulos externos y ECC sin inicializar, verificaciones omitidas.
- `python scripts/hub.py check-docs --base origin/main`: Salida 0. Alcance del comando: cambios hasta HEAD.
- `python -m unittest tests.test_phase_report -q`: Salida 0. 12 pruebas.
- `python -m unittest tests.test_bootstrap -q`: Salida 0. 7 pruebas con el inventario de hooks preservado.
- `python scripts/hub.py report render --data docs/reports/data/PHASE_11_3_1.json`: Salida 0. Reporte determinista de 19 secciones.
- `python scripts/hub.py report latest`: Salida 0. Indice actualizado a 11.3.1.
- `python scripts/hub.py report check`: Salida 0. Reportes e indice reproducibles.
- `git diff --check`: Salida 0.

## 8. Resultados reales de pruebas

| Prueba | Estado | Evidencia |
|---|---|---|
| Delegacion y hooks sinteticos | ✅ pasó | Descendientes Windows, timeout, cancelacion, exceso de salida, preflight simulado, estado y admision cruzada. |
| Suite completa | ✅ pasó | 184 pruebas. Incluye herencia, bootstrap y render de 19 secciones. |
| Runtime Codex objetivo | ⏳ pendiente | Fuente revisada. Inferencia, acceso a credenciales y controles efectivos de red y sandbox sin ejecutar. |

## 9. Evidencia de funcionamiento

- La tabla de SECURITY_REVIEW.md registra ocho hallazgos con evidencia, mitigacion y riesgo residual.
- Orquestador, entrada sin cache mas salida: no medido. Ejecutores reales: cero invocaciones.
- Prueba sintetica de Windows: 64 KiB de UTF-8 intactos por stdin; 64 KiB mas un byte rechazado.

## 10. Riesgos y hallazgos de seguridad

- Activacion bloqueada hasta comprobar aislamiento del almacen, red y precedencia efectiva de configuracion en el runtime objetivo.
- La admision y el ledger son cooperativos. Las referencias de evidencia sirven para citacion. La inyeccion semantica sigue siendo posible.

## 11. Decisiones técnicas y justificación

- Contener con el Job Object del sistema y usar pipes: Permite terminar descendientes y limitar la captura sin dependencias nuevas ni temporales del lanzador.
- Mantener el stack Python y el ledger comun: Los controles reutilizan el bloqueo de proyecto y su protocolo de recuperacion.

## 12. Consumo de tokens por agente y modelo

No registrado en la evidencia disponible.

## 13. Costos medidos

No registrado en la evidencia disponible.

## 14. Duración de la fase

Focalizadas de delegacion y hooks: 85.080 s. Suite completa: 322.057 s. Duracion total de la fase: no medida.

## 15. Problemas encontrados y soluciones

No registrado en la evidencia disponible.

## 16. Componentes pendientes

- Revision independiente y aprobacion explicita del mantenedor antes de cualquier activacion.
- Pruebas autorizadas con datos sinteticos para comprobar credenciales, compatibilidad del Job con el sandbox y red efectiva del runtime.

## 17. Decisiones que requieren autorización

- Revision local y pruebas sinteticas. Sin cambios de infraestructura, inferencia, publicacion ni fusion.

## 18. Commits, Pull Requests y enlaces

**Commits:**
- 2b53d64 (base)

**Pull Requests:**
- PR 11 (base)

**Enlaces:**
No registrado en la evidencia disponible.

## 19. Recomendación para la siguiente fase

Entregar evidencia y comandos de commit. Para revertir, conservar el ledger para auditoria y revertir los archivos versionados con la compuerta cerrada.
