# Reporte de fase 10.2: Reducci?n de contexto

Documento sintético generado de forma determinista. No incluye registros completos.

## 1. Número de fase y objetivo

Fase 10.2: Reducci?n de contexto

Objetivo: Reducir al menos 30 % del volumen de instrucciones del n?cleo y preservar las pol?ticas obligatorias.

## 2. Resumen ejecutivo

- Alcance completo con copias y plantillas: 33.882 ? 21.203 bytes (?37,42 %), unos 8.470 ? 5.301 tokens.
- Pol?tica JSON id?ntica al interpretarla. Claude importa AGENTS.md y el perfil conserva sus dos skills precargadas.
- La copia Codex de token-budget est? protegida. Las tres copias se conservaron id?nticas. Las dos skills ECC siguen bajo demanda.

## 3. Estado inicial y estado final

**Estado inicial:**
- Base 66d15f4 en feat/token-optimization, PR 11.

**Estado final:**
- N?cleo fuente: 14.821 ? 10.087 bytes (?31,94 %), unos 3.705 ? 2.522 tokens.
- Con copias gestionadas: 29.904 ? 17.817 bytes (?40,42 %), unos 7.476 ? 4.454 tokens.
- Componentes medidos al inicio de Claude: 20.882 ? 9.684 bytes (?53,63 %), unos 5.220 ? 2.421 tokens.
- Estimaciones por bytes UTF-8 con LF ? 4.

## 4. Componentes implementados

- AGENTS.md re?ne seguridad, registro, presupuestos y delegaci?n. CLAUDE.md lo importa. El perfil conserva el flujo de trabajo y el registro de ejecuciones.
- La plantilla permite un traspaso breve con enlace al reporte de 19 secciones.

## 5. Archivos creados y modificados

Creados:
No registrado en la evidencia disponible.

Modificados:
- AGENTS.md, CLAUDE.md, MODEL_POLICY.json y perfiles orchestrator
- scripts/phase_report.py, tests/test_phase_report.py y templates/PHASE_REPORT.md
- Registros y reportes de fase bajo docs/
- templates/project/TOKEN_METRICS.md
- docs/QUALITY_REPORT.md

## 6. Versiones y dependencias

No registrado en la evidencia disponible.

## 7. Comandos relevantes ejecutados

- `python scripts/hub.py sync`: Acceso denegado en .agents. Se conservaron las copias originales de token-budget.
- `python scripts/hub.py validate`: Pas?. 30 perfiles y 43 skills. Subm?dulos sin inicializar.
- `python scripts/hub.py check-docs --base origin/main`: Pas? sobre el historial del PR. WORK_LOG y CHANGELOG revisados tambi?n en el diff local.
- `git -c core.safecrlf=false diff --check 66d15f4`: Pas?.
- `python scripts/hub.py report check`: Pas?.

## 8. Resultados reales de pruebas

| Prueba | Estado | Evidencia |
|---|---|---|
| python -m unittest discover -s tests -p test_phase_report.py | ✅ pasó | 12 pruebas |
| python -m unittest discover -s tests -p test_model_policy.py | ✅ pasó | 14 pruebas |
| python -m unittest discover -s tests -p test_project_install.py | ✅ pasó | 16 pruebas |
| python -m unittest discover -s tests -p test_bootstrap.py | ✅ pasó | 7 pruebas |
| python -m unittest discover -s tests | ✅ pasó | 159 pruebas. Se corrigi? la cabecera de Run report que detectaron validate y la primera ejecuci?n. |

## 9. Evidencia de funcionamiento

- Comparaci?n sem?ntica del JSON con 66d15f4, perfiles sincronizados y copia importada mediante @AGENTS.md.
- Las pruebas del instalador cubren actualizaciones gestionadas y preservaci?n de CLAUDE.md personalizado.
- Sesi?n principal sin medici?n en tiempo real. No hubo ejecutores.

## 10. Riesgos y hallazgos de seguridad

- Claude no se ejecut?. Validaci?n de carga mediante inspecci?n est?tica. Los subm?dulos est?n sin inicializar.

## 11. Decisiones técnicas y justificación

- Importaci?n expl?cita: Carga el acuerdo com?n en Claude sin duplicar el texto.
- ECC bajo demanda: Se mantiene el registro externo y se documenta un procedimiento local cuando falten las skills.

## 12. Consumo de tokens por agente y modelo

No registrado en la evidencia disponible.

## 13. Costos medidos

No registrado en la evidencia disponible.

## 14. Duración de la fase

No registrado en la evidencia disponible.

## 15. Problemas encontrados y soluciones

- La primera ejecuci?n fall? en dos pruebas de bootstrap por la cabecera del perfil: Se restaur? la cabecera contractual y se repitieron la suite y las pruebas de bootstrap.

## 16. Componentes pendientes

- Compactaci?n de token-budget pendiente de permiso de escritura para su copia Codex.

## 17. Decisiones que requieren autorización

No registrado en la evidencia disponible.

## 18. Commits, Pull Requests y enlaces

**Commits:**
- Base 66d15f4

**Pull Requests:**
- PR 11

**Enlaces:**
No registrado en la evidencia disponible.

## 19. Recomendación para la siguiente fase

Traspaso para revisi?n de la fase 10.2.
