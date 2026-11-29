# Reporte de fase NN: <título>

> Plantilla de reporte consolidado de fase. Generar con `python scripts/hub.py report render --data docs/reports/data/PHASE_NN.json` (en proyectos: `.agent-hub/bin/phase_report.py render ...`) y luego `report latest`. Reglas: documento autocontenido y sintético; sin logs completos; sin credenciales, tokens, datos de trabajo ni conversaciones privadas; sin rutas personales innecesarias. Cada prueba se marca como `realizada (pasó)`, `realizada (falló)`, `pendiente` o `no medido`. Nunca afirmar una prueba que no se ejecutó.
> Para un traspaso breve, usa `"brief_latest": true` en el JSON. LATEST_REPORT.md incluye el resumen ejecutivo y enlaza el reporte completo.

## 1. Número de fase y objetivo
Fase NN y objetivo en una o dos frases.

## 2. Resumen ejecutivo
Qué se entregó, qué quedó pendiente y el veredicto de calidad, en pocos puntos.

## 3. Estado inicial y estado final
Estado del repositorio o producto antes y después de la fase.

## 4. Componentes implementados
Componentes, scripts o documentos creados o cambiados y su propósito.

## 5. Archivos creados y modificados
Lista de rutas relativas al repositorio, con conteo por directorio cuando sea grande.

## 6. Versiones y dependencias
Versiones de Python, Node, herramientas y dependencias relevantes. Solo las usadas.

## 7. Comandos relevantes ejecutados
Comandos exactos y su resultado final (una línea), sin logs completos.

## 8. Resultados reales de pruebas
Tabla de pruebas con estado: `realizada (pasó)`, `realizada (falló)`, `pendiente` o `no medido`.

## 9. Evidencia de funcionamiento
Evidencia verificable: salidas resumidas, capturas o rutas a artefactos.

## 10. Riesgos y hallazgos de seguridad
Riesgos abiertos, hallazgos de seguridad y su mitigación.

## 11. Decisiones técnicas y justificación
Decisión, alternativas consideradas y motivo.

## 12. Consumo de tokens por agente y modelo
Tokens, llamadas a herramientas y duración por agente y modelo, con fila de total. Indicar la fuente de cada cifra o `no medido`.

## 13. Costos medidos
Costos reales medidos con su fuente. No estimar sin indicarlo.

## 14. Duración de la fase
Duración total medida o `no medido`.

## 15. Problemas encontrados y soluciones
Problema y solución aplicada.

## 16. Componentes pendientes
Trabajo no completado y motivo.

## 17. Decisiones que requieren autorización
Acciones que necesitan aprobación explícita del responsable.

## 18. Commits, Pull Requests y enlaces
Commits, PRs y enlaces de referencia. Sin tokens ni URLs privadas.

## 19. Recomendación para la siguiente fase
Siguiente fase propuesta, prerrequisitos y riesgos a vigilar.
