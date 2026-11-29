Copia de PHASE_09_6_REPORT.md

# Reporte de fase 09.6: Ejecución controlada del piloto OpenViking

Documento sintético generado de forma determinista. No incluye registros completos.

## 1. Número de fase y objetivo

Fase 9.6: Ejecución controlada del piloto OpenViking

Objetivo: Verificar el perímetro previo al piloto y medir eficiencia solo después del hito de seguridad.

## 2. Resumen ejecutivo

- BLOQUEADO. No se acreditó una VM aislada y se detectaron dos interfaces Ethernet activas. El servidor estándar inicializa MCP al arrancar.

## 3. Estado inicial y estado final

**Estado inicial:**
- Protocolo de fase 9.5 y laboratorio existente.

**Estado final:**
- OpenViking detenido. Configuración y pruebas preparadas para un perímetro autorizado.

## 4. Componentes implementados

- Matriz de controles y bloque PowerShell de preparación.

## 5. Archivos creados y modificados

Creados:
- docs/reports/OPENVIKING_PILOT_PREFLIGHT.md
- docs/reports/data/PHASE_09_6.json
- docs/reports/PHASE_09_6_REPORT.md

Modificados:
- docs/WORK_LOG.md
- docs/reports/LATEST_REPORT.md

## 6. Versiones y dependencias

- OpenViking 0.5.6, runtime existente.

## 7. Comandos relevantes ejecutados

- `Get-VM`: VirtualizationException, no se pudo acreditar una VM
- `Get-NetAdapter -IncludeHidden / Get-NetRoute`: CIM 0x80041003 para ambos
- `NetworkInterface.GetAllNetworkInterfaces()`: Dos Ethernet activas y una loopback activa
- `Lectura de openviking/server/app.py`: Se monta /mcp y se inicializa mcp_lifespan en el arranque estándar
- `python scripts/hub.py report render / latest / check`: informe y puntero generados, chequeo correcto

## 8. Resultados reales de pruebas

| Prueba | Estado | Evidencia |
|---|---|---|
| Contención de red con Ollama local | ❌ falló | El entorno observado tiene interfaces Ethernet activas y no se acreditó perímetro aislado. |
| Arranque estándar sin MCP | ❌ falló | El código del runtime inicia el gestor MCP. No hubo arranque. |
| Configuración independiente, clave y ACL | ⏳ pendiente | Bloque de preparación entregado para una VM desechable. Sin ejecución ni generación de claves en el host. |
| Autenticación ausente e incorrecta | ⏳ pendiente | Sin peticiones al servidor. |
| Solicitud autorizada y aislamiento entre cuentas y proyectos | ⏳ pendiente | Sin peticiones ni ingesta. |
| Hito B, A/B de cinco consultas | ⏳ pendiente | Depende de A. Tokens, exactitud, cobertura, latencia, indexación y consumo sin medir. |

## 9. Evidencia de funcionamiento

- [Bloque PowerShell de preparación](OPENVIKING_PILOT_PREFLIGHT.md).
- Al reanudar, A usará recuperación convencional selectiva sobre el corpus sintético congelado, por ejemplo BM25 con k fijo, con las mismas consultas y rúbrica que B. El límite de contexto se fija antes de ejecutar.
- Checkpoint: cambios separados en ramas locales basadas en main. Publicaci?n y PR draft pendientes de autenticaci?n GitHub.

## 10. Riesgos y hallazgos de seguridad

- Loopback controla la escucha, no la salida. Los controles del servidor y el perímetro deben verificarse antes de medir.

## 11. Decisiones técnicas y justificación

- Detener la ejecución: Sin contención acreditada y con activación MCP en el arranque estándar.

## 12. Consumo de tokens por agente y modelo

No registrado en la evidencia disponible.

## 13. Costos medidos

No registrado en la evidencia disponible.

## 14. Duración de la fase

No medida.

## 15. Problemas encontrados y soluciones

No registrado en la evidencia disponible.

## 16. Componentes pendientes

- Verificar perímetro en una VM ya aprovisionada, resolver el arranque sin MCP y completar las pruebas HTTP de aislamiento.
- Consumo de agentes sin medir. Sin subagentes.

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

Aplicar el bloque de preparación dentro de la VM y cerrar el arranque sin MCP antes de probar autenticación, aislamiento y eficiencia.
