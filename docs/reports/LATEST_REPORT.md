Copia de PHASE_06_2_REPORT.md

# Reporte de fase 06.2: MCP nativo y cierre de Agent Memory

Documento sintético generado de forma determinista. No incluye registros completos.

## 1. Número de fase y objetivo

Fase 6.2: MCP nativo y cierre de Agent Memory

Objetivo: Portar el arreglo del presupuesto al PR #6, verificar la seguridad del ciclo de Agent Memory y registrar las integraciones nativas de Codex en el Hub.

## 2. Resumen ejecutivo

- El instalador full registra GitHub, ClickUp y Context7. Agent Memory se configura bajo demanda.
- El servicio real arrancó y estuvo saludable. El stop preservó un proceso ajeno, incluso cuando respondió a livez y figuró en el PID del Hub.
- La parada viva se cerró de forma segura por falta de acceso CIM. Context7 respondió directamente por MCP HTTP, pero Codex no pudo completar el handshake de red. GitHub y ClickUp requieren autenticación nativa.

## 3. Estado inicial y estado final

**Estado inicial:**
- PR #6 en dd252ab con CI fallida. PR #7 en 506c623 con CI exitosa, según estado inicial confirmado por el owner. Sin MCP nativos registrados.

**Estado final:**
- Cambios en el workspace y parche del PR #6 probado sobre una exportación del árbol base. Publicación, CI actualizada y verificación completa pendientes.

## 4. Componentes implementados

- Instalador, registro HTTP nativo de Codex, puente stdio local, ciclo de vida Compose y pruebas del presupuesto.

## 5. Archivos creados y modificados

Creados:
- docs/SECURITY_REVIEW.md
- docs/reports/data/PHASE_06_2.json
- docs/reports/PHASE_06_2_REPORT.md

Modificados:
- scripts/hub.py
- scripts/memory.py
- scripts/project_install.py
- tests/test_memory.py
- tests/test_bootstrap.py
- tests/test_inheritance.py
- tests/test_project_install.py
- docs/CODEX.md
- docs/CHANGELOG.md
- docs/WORK_LOG.md
- docs/PROJECT_BRIEF.md
- docs/TASK_PLAN.md
- docs/QUALITY_REPORT.md
- docs/decisions/0006-agent-memory.md
- docs/reports/LATEST_REPORT.md

## 6. Versiones y dependencias

- Windows, Python 3.13 y Agent Memory fijado en 5c9e2e6. El arranque real instaló iii 0.25.1 en el proyecto temporal.

## 7. Comandos relevantes ejecutados

- `python -m unittest discover -s tests`: 178 pruebas en el árbol del PR #7 y 175 en la exportación aislada del PR #6.
- `python scripts/hub.py validate`: Pasó en ambos árboles. En la exportación no se pudieron leer gitlinks ni verificar submódulos.
- `python -m compileall -q scripts tests; git diff --check`: Validación de sintaxis y diferencias del workspace.
- `python scripts/hub.py memory configure-codex|start|status|stop --target PROYECTO`: Registro idempotente, arranque y estado saludable. Parada viva incompleta por CIM denegado. Tras la limpieza controlada, el servicio quedó stopped y sin listeners.
- `codex.cmd app-server con config/read, mcpServerStatus/list y mcpServer/tool/call`: Detectó tres entradas del proyecto. El intento nativo de Context7 falló en el handshake de red.
- `MCP HTTP initialize, tools/list y tools/call`: Context7 devolvió un resultado de resolve-library-id sobre Python. Los endpoints de GitHub y ClickUp devolvieron HTTP 401 sin autenticación.

## 8. Resultados reales de pruebas

| Prueba | Estado | Evidencia |
|---|---|---|
| Presupuesto PR #6 | ✅ pasó | Los transcritos de prueba incluyen type assistant. Suite aislada en Windows. |
| Proceso ajeno | ✅ pasó | El proceso Python siguió vivo, aun al responder con HTTP 200 y aparecer en memory.pid. |
| Agent Memory stop en servicio vivo | ⏳ pendiente | El proveedor se negó a señalizar cuando Get-CimInstance devolvió acceso denegado. El sandbox permitió retirar los procesos de la prueba y confirmar que los listeners cerraron. |
| Context7 por Codex nativo | ❌ falló | El endpoint respondió por transporte MCP HTTP directo. El cliente nativo devolvió error al enviar initialize. |
| GitHub y ClickUp por Codex nativo | ⏳ pendiente | Se requiere un token GitHub de lectura y consentimiento OAuth ClickUp. |

## 9. Evidencia de funcionamiento

- Codex se ejecutó sin turnos de modelo en la prueba del app-server. Consumo de tokens de esta sesión no medido. Sin ejecutores, Claude Code ni APIs de pago.

## 10. Riesgos y hallazgos de seguridad

- El proveedor requiere lectura confiable de identidad de procesos para apagar una instancia viva. El TOML local de memoria incluye rutas de máquina y se debe preservar fuera de commits de proyectos compartidos.

## 11. Decisiones técnicas y justificación

- Reciclar los endpoints GitHub y ClickUp del registro: El TOML administrado usa una fuente por endpoint y la reconciliación conserva configuraciones locales.
- Delegar el apagado solo al flujo Compose comprobado: Evita las rutas heredadas orientadas a PID y el apagado por árbol del Hub.

## 12. Consumo de tokens por agente y modelo

No registrado en la evidencia disponible.

### Consumo medido por usage_tracker (orquestador y ejecutores por separado)

| Rol | Modelo | Entrada | Salida | Escritura caché | Lectura caché | Mensajes |
|---|---|---|---|---|---|---|
| ejecutores | claude-sonnet-5-5 | 156 | 55497 | 280267 | 6830080 | 78 |
| orquestador | claude-opus-5-5 | 292 | 110801 | 401405 | 12900746 | 143 |

## 13. Costos medidos

No registrado en la evidencia disponible.

## 14. Duración de la fase

No registrado en la evidencia disponible.

## 15. Problemas encontrados y soluciones

- El sandbox deniega escribir .git y .codex del Hub y el proceso no tiene lectura CIM: Entrega local y parche aislado para publicar. Repetir parada y lectura nativa desde el entorno autorizado antes de fusionar.

## 16. Componentes pendientes

- Publicar cambios y observar CI de ambos PR. Repetir stop vivo, autenticar GitHub y ClickUp y comprobar las tres lecturas por el cliente nativo.

## 17. Decisiones que requieren autorización

- El owner autorizó implementación y actualización de ramas de los PR, con sandbox vigente y sin fusionar.

## 18. Commits, Pull Requests y enlaces

**Commits:**
No registrado en la evidencia disponible.

**Pull Requests:**
- #6 en dd252ab
- #7 en 506c623

**Enlaces:**
- https://github.com/Peppe8044/my-agent-skill-hub/pull/6
- https://github.com/Peppe8044/my-agent-skill-hub/pull/7

## 19. Recomendación para la siguiente fase

Verificar los checks de ambos PR, las tres lecturas nativas y el cierre normal del servicio. Para revertir una instalación, usar el respaldo del instalador y retirar la entrada local de memoria.
