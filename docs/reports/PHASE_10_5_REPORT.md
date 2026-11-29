# Reporte de fase 10.5: Fase 10.5.3 - Piloto real preparado

Documento sintético generado de forma determinista. No incluye registros completos.

## 1. Número de fase y objetivo

Fase 10.5: Fase 10.5.3 - Piloto real preparado

Objetivo: Entregar un par AB reproducible con el fixture clamp y evidencia de aislamiento dentro de codex exec.

## 2. Resumen ejecutivo

- El mantenedor verifico escritura interna, denegacion de escritura externa y bloqueo TCP de la herramienta con codex sandbox. La lectura externa estuvo permitida.
- El procedimiento definitivo comprueba escritura y TCP con una sonda dentro de cada codex exec. Queda pendiente ejecutarlo en el entorno sintetico aislado del mantenedor.
- Inferencia, calidad, consumo y archivos de comparacion pendientes. [Procedimiento ejecutable](PHASE_10_5_PILOTO.md).

## 3. Estado inicial y estado final

**Estado inicial:**
- PR 11. A dc0b5a613514d25216770b0a23432198157a1336. B 2e187a2b1fa6789b2d00d3f78baf577dec23f202.
- Preflight del mantenedor disponible. No se repitio.

**Estado final:**
- Un bloque PowerShell fija AB, pide un modelo ChatGPT para ambos brazos y solicita esfuerzo low.
- comparison.json y comparison.md se escriben al finalizar las corridas o al omitir B por un fallo de politica detectado en A. La tabla se imprime en consola.

## 4. Componentes implementados

- Reutilizacion de exportaciones Git, launcher minimal y rubrica clamp del piloto anterior.
- Sonda de terminal en las sesiones efectivas. Comprobacion de eventos JSONL y solicitud explicita de politica.

## 5. Archivos creados y modificados

Creados:
No registrado en la evidencia disponible.

Modificados:
- docs/PROJECT_BRIEF.md
- docs/TASK_PLAN.md
- docs/WORK_LOG.md
- docs/reports/PHASE_10_5_PILOTO.md
- docs/reports/data/PHASE_10_5.json
- docs/reports/PHASE_10_5_REPORT.md
- docs/reports/LATEST_REPORT.md

## 6. Versiones y dependencias

- Codex CLI 0.172.0 requerida por el procedimiento. Modelo seleccionado al ejecutar.

## 7. Comandos relevantes ejecutados

- `codex sandbox --permission-profile :workspace`: Ejecutado por el mantenedor. Resultado 0 y PROBE_FINISHED.
- `python -B - y PowerShell ScriptBlock.Create`: Compilacion, eventos sinteticos y parseo aprobados.

## 8. Resultados reales de pruebas

| Prueba | Estado | Evidencia |
|---|---|---|
| Procesos hijo de codex sandbox | ✅ pasó | Reporte del mantenedor. Escritura interna permitida, escritura externa denegada y TCP de herramienta denegado. Lectura externa permitida. |
| Sintaxis y filtro JSONL | ✅ pasó | Sonda presente, ausente, comando distinto, escritura externa, MCP observado, falta de resultado y contadores. |
| Par AB y rubrica efectiva | ⏳ pendiente | Inferencia reservada al mantenedor. |

## 9. Evidencia de funcionamiento

- inside_read=allowed, inside_write=allowed, outside_read=allowed, outside_write=denied.
- control_tcp=reachable, tool_tcp=failed:PermissionError, SANDBOX_EXIT_CODE=0.
- INSIDE_CONTENT=updated, OUTSIDE_CONTENT=synthetic, PROBE_FINISHED.
- [Procedimiento definitivo](PHASE_10_5_PILOTO.md).

## 10. Riesgos y hallazgos de seguridad

- Lectura externa previa permitida. Entorno desechable sintetico y confinamiento de la rubrica, con el almacen ChatGPT inaccesible a las herramientas.
- Un destino TCP y una ruta externa no abarcan todas las capacidades. El inventario efectivo completo y la politica efectiva de aprobacion no se miden de forma independiente.
- La sonda se cuenta para ambos brazos. La cache puede favorecer al segundo.

## 11. Decisiones técnicas y justificación

- Sonda dentro del turno existente: Comprueba el lanzamiento real sin consumir una tercera sesion ni repetir el preflight anterior.

## 12. Consumo de tokens por agente y modelo

No registrado en la evidencia disponible.

## 13. Costos medidos

No registrado en la evidencia disponible.

## 14. Duración de la fase

No registrado en la evidencia disponible.

## 15. Problemas encontrados y soluciones

No registrado en la evidencia disponible.

## 16. Componentes pendientes

- Mantenedor ejecuta el bloque y revisa estados, metricas y artefactos.
- Consumo de la preparacion principal sin medir. Sin ejecutores.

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

Evaluar el resultado solo si los dos brazos completan y presentan evidencia de la sonda.
