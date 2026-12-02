# Reporte de fase 12.5.1: Hardening para versión estable restringida

Documento sintético generado de forma determinista. No incluye registros completos.

## 1. Número de fase y objetivo

Fase 12.5.1: Hardening para versión estable restringida

Objetivo: Registrar la revisión parcial y cerrar las condiciones locales de core/minimal con supervisión humana.

## 2. Resumen ejecutivo

- Launch exige una revisión Git limpia y coincidente. Update explícito migra manifiestos sin sustituir personalizaciones válidas.
- Se reforzaron los hooks obligatorios, el preflight MCP y la recuperación si fallan escrituras.
- Core/minimal es candidato restringido. REAL_LAUNCH_APPROVED sigue False y los clientes independientes siguen sin verificar.

## 3. Estado inicial y estado final

**Estado inicial:**
- Base af848bcd87519c48c1771a3b898fe212714659e5 en integration/game-studio-core, PR #12.
- Revisión parcial 12.5 con SEC-03 y SEC-04 como condiciones de core/minimal.

**Estado final:**
- Controles locales de SEC-03 y SEC-04 implementados. Mitigaciones adicionales para SEC-06, SEC-07 y SEC-08.
- El Hub conserva los perfiles experimentales fuera del alcance estable.

## 4. Componentes implementados

- Política y hooks, manifiesto y launch, inventario de Codex MCP, instalador y rollback.

## 5. Archivos creados y modificados

Creados:
- docs/AGENT_RUNS.md
- docs/reports/data/PHASE_12_5.json
- docs/reports/data/PHASE_12_5_1.json
- docs/reports/PHASE_12_5_REPORT.md
- docs/reports/PHASE_12_5_1_REPORT.md
- tests/test_phase_12_5_1.py

Modificados:
- docs/CHANGELOG.md
- docs/EXCEPTIONS.md
- docs/GOVERNANCE.md
- docs/INTEGRATION_BOOTSTRAP.md
- docs/PROJECT_BRIEF.md
- docs/QUALITY_REPORT.md
- docs/SECURITY_REVIEW.md
- docs/TASK_PLAN.md
- docs/WORK_LOG.md
- docs/reports/LATEST_REPORT.md
- scripts/bootstrap.py
- scripts/hooks_manager.py
- scripts/mcp_profiles.py
- scripts/model_policy.py
- scripts/project_install.py
- tests/support.py
- tests/test_bootstrap.py
- tests/test_external_install.py
- tests/test_inheritance.py
- tests/test_mcp_profiles.py
- tests/test_model_policy.py

## 6. Versiones y dependencias

- Python 3.13.15 y Git 2.55.0.windows.5. Se reutilizaron unittest y el generador de informes. Sin dependencias nuevas.

## 7. Comandos relevantes ejecutados

- `python -m unittest tests.test_phase_12_5_1 tests.test_model_policy.SettingsTests tests.test_bootstrap tests.test_mcp_profiles tests.test_hooks_manager.HooksInstallTests.test_rollback_restores_settings tests.test_hooks_manager.ToggleRollbackTests tests.test_external_install.PlacementTests.test_unavailable_keeps_previously_installed_external_files`: 30 pruebas aprobadas en 54.599 s.
- `python -m unittest discover -s tests`: 201 pruebas aprobadas en 318.348 s, una sola corrida completa.
- `python scripts/hub.py validate`: Salida 0. Se omitieron hashes externos y hooks ECC por submódulos sin inicializar.
- `python scripts/hub.py report render --data ... --usage-dir .agent-hub/nonexistent-phase-12-5-1-usage; python scripts/hub.py report latest`: Se generaron las dos fases a partir de sus datos y se actualizó LATEST_REPORT.
- `python scripts/hub.py report check`: Salida 1. Su valor predeterminado incorpora el ledger local, que introduce deriva en informes históricos y nuevos.
- `python scripts/hub.py report check --usage-dir .agent-hub/nonexistent-phase-12-5-1-usage`: Salida 0. Compara todos los informes a partir de su JSON sin mezclar el ledger local.
- `python scripts/hub.py check-docs --base origin/main`: Salida 0. WORK_LOG y CHANGELOG también se comprobaron en el diff local.
- `git diff --check`: Salida 0. Se revisaron por separado los archivos nuevos y se analizaron sintácticamente los 12 archivos Python tocados.

## 8. Resultados reales de pruebas

| Prueba | Estado | Evidencia |
|---|---|---|
| Regresión focalizada final | ✅ pasó | 30 pruebas en 54.599 s. Una corrida complementaria de 41 pruebas en 104.675 s incluyó delegación y herencia. |
| Suite completa | ✅ pasó | 201 pruebas en 318.348 s, una sola corrida. |
| Recuperación, rutas e integridad | ✅ pasó | Fallo parcial de escritura del manifiesto tras cambiar settings, restauración de bytes y reintento. Fallo persistente, marca y bloqueo. Traversal, junction de Windows, hard link y manifiesto posterior alterado rechazados. |
| Validación del Hub, documentación y diff | ✅ pasó | validate, check-docs, diff check y comprobación sin ledger local. |
| Report check con el ledger local predeterminado | ❌ falló | Deriva causada por datos fuera del JSON de las fases. La verificación determinista con directorio vacío pasa. |
| Consumo real de Codex y costo | ➖ no medido | Sin telemetría de sesión. Objetivo de 20000 tokens de entrada sin caché más salida, sin límite duro. |
| Runtime de clientes, credenciales e integraciones | ⏳ pendiente | Fuera de esta ejecución. Únicamente fixtures locales y procesos simulados. |

## 9. Evidencia de funcionamiento

- Un ejecutor Codex, sin Claude, subagentes, MCP externos ni benchmarks de inferencia.
- Git identificó la revisión base del checkout de trabajo y la marcó como modificada. No se usó como garantía de contenido.
- Se conservaron Godot y pixel art locales en el perfil candidato.
- Coincidencia, ausencia y diferencia de revisión, checkout modificado, conservación de personalizaciones y migración explícita con fixtures.
- Codex serializa el transporte efectivo como streamable_http según la implementación pública. https://github.com/openai/codex/blob/main/codex-rs/cli/src/mcp_cmd.rs
- La suite verificó la compuerta de delegación con REAL_LAUNCH_APPROVED en False.

## 10. Riesgos y hallazgos de seguridad

- SEC-01, SEC-02, SEC-05, SEC-09 y SEC-10 conservan los límites documentados en SECURITY_REVIEW.md.
- Cortes abruptos, fallos de recuperación o cambios concurrentes pueden requerir intervención. Una marca pendiente bloquea launch.
- Los hooks y el ledger son controles cooperativos. La configuración y el aislamiento efectivos de los clientes quedan pendientes.

## 11. Decisiones técnicas y justificación

- Registrar commit y estado del checkout: El SHA aporta procedencia. Los cambios locales y los estados Git no verificables bloquean launch.
- Esquema de respaldo con hashes antes y después: Restringe restauraciones a rutas y contenido previstos. Los respaldos de esquemas anteriores requieren revisión manual.

## 12. Consumo de tokens por agente y modelo

No registrado en la evidencia disponible.

## 13. Costos medidos

No registrado en la evidencia disponible.

## 14. Duración de la fase

Corrida focalizada final de 54.599 s, complementaria de 104.675 s y suite completa de 318.348 s. Duración total de fase no medida.

## 15. Problemas encontrados y soluciones

- La primera corrida focalizada tuvo dos fallos en 95 pruebas: Respaldar settings locales de una instalación inicial y ajustar la aserción que excluía solo el manifiesto al producirse un nuevo respaldo. Los casos pasaron en las corridas siguientes.
- El verificador predeterminado intenta mezclar el ledger local con cada fase: Ejecutar render y check con un directorio de uso vacío. Se conservó el ledger y el generador.

## 16. Componentes pendientes

- Verificar runtime independiente, credenciales y configuración efectiva antes de ampliar el alcance. Instalación en indie-game-studio sin verificar.

## 17. Decisiones que requieren autorización

- La publicación restringida requiere aprobación explícita del mantenedor. REAL_LAUNCH_APPROVED sigue False.

## 18. Commits, Pull Requests y enlaces

**Commits:**
- Base af848bcd87519c48c1771a3b898fe212714659e5. Sin commit, push ni merge durante la fase.

**Pull Requests:**
- #12

**Enlaces:**
- https://github.com/Peppe8044/my-agent-skill-hub/pull/12

## 19. Recomendación para la siguiente fase

Entregar cambios locales y evidencia. Publicación y lanzamiento real pendientes de autorización y verificación aplicable.
