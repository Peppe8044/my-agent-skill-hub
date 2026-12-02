# Plan de fase 10.3

1. Revisar contratos de hooks, política, persistencia y CLI de Codex.
2. Serializar admisión, reserva y conciliación. Registrar límites por perfil y umbrales con evidencia numérica.
3. Probar carreras y datos históricos con eventos sintéticos. Ejecutar suite y gates, y renderizar el reporte de fase.

## Fase 10.4

Reusar Python y los launchers del hub. Separar perfil MCP del paquete instalado, filtrar por sesión y conservar archivos personalizados. Revisar diferencias de cliente, validar con fixtures aislados y registrar métricas disponibles. Riesgos principales: configuraciones heredadas y conectores fuera del control de MCP.

## Fase 10.5.0

Congelar commits y fixture clamp, verificar el launcher y los contadores con eventos sintéticos, y entregar el bloque al mantenedor. La medición se ejecutará fuera del sandbox con inferencia en loopback. Controlar caché, orden y paridad de calidad.

## Fase 10.5.3

1. Registrar la evidencia del mantenedor sin repetir la prueba de codex sandbox.
2. Reutilizar los commits, el launcher B y la rubrica existentes. Exigir evidencia de la herramienta real y conservar resultados sanitizados.
3. Validar sintaxis y eventos sinteticos, renderizar el reporte y entregar el comando. El mantenedor ejecuta la inferencia.


## Fase 10.6. Herencia permanente

Completados la matriz de CLI, los hashes de archivos gestionados, la preservacion de personalizaciones y el ciclo de reportes instalado. Verificacion final con suite y validadores del Hub. Evidencia en reports/PHASE_10_6_REPORT.md.

## Plan 11.1

1. Revisar lanzadores, perfiles y hooks en PR 7 y HEAD.
2. Validar contrato, fallos y telemetria con un ejecutor simulado.
3. Detener el arranque real si no hay control obligatorio de procesos.
4. Ejecutar gates locales y publicar la evidencia en el reporte de fase.

## Plan 11.2

1. Reusar el ledger, bloqueo y perfil minimal de Python. Registrar la decision
   cooperativa y los riesgos del shell general en ADR 0008.
2. Implementar reserva compartida, conciliacion y recuperacion. Conservar
   reservas y cupo mientras el consumo sea incierto.
3. Heredar el lanzador cerrado y probarlo con procesos sinteticos.
4. Ejecutar suite y gates, renderizar el informe y entregar comandos de commit.

Verificado con 180 pruebas, validacion del Hub y reporte determinista.
La revision del binario real y la aprobacion de activacion quedan pendientes
del mantenedor. Las reservas desconocidas requieren recuperacion del operador.

## Fase 11.3.1

- [x] Revisar confiabilidad del arbol de procesos, presupuesto compartido,
  recuperacion, argumentos y salidas del ejecutor.
- [x] Preparar correcciones locales y evidencia reproducible para el revisor.
- [ ] Antes de activar, verificar en el runtime objetivo el acceso efectivo
  a credenciales, la configuracion final y la red de herramientas.
- [ ] Revision independiente y autorizacion explicita del mantenedor.


## Fase 12.1

1. Inventariar los cambios de PR 7, 8, 9 y 11 y registrar origen y descartes.
2. Adaptar la configuracion segura de Codex y conectar el tipo Godot con la
   instalacion gestionada, manteniendo el perfil MCP independiente.
3. Verificar alta y actualizacion de proyectos, demo Pixel Art, suite y
   gates. Registrar limitaciones del runtime y generar el reporte 12.1.

Integracion, pruebas y reporte de 19 secciones completados. Suite final
de 187 pruebas aprobadas. Quedan pendientes la revision del runtime real
de Codex y la verificacion local de Pillow 13.0.0 en un entorno autorizado.

## Fase 12.4

Verificar defaults y manifiestos. Cambiar los puntos de entrada existentes sin cambiar el stack. Probar altas, perfiles, actualizacion y lanzamiento simulado. Ejecutar suite y generar informe determinista.

## Fase 12.5.1

1. Registrar la revisión independiente parcial de 12.5.
2. Validar el hook obligatorio, separar launch de update y registrar procedencia Git.
3. Revalidar el inventario MCP efectivo y probar restauración, rutas y bloqueo residual.
4. Ejecutar pruebas focalizadas, suite completa y verificaciones de documentación.
5. Entregar evidencia local y límites de aprobación al mantenedor.

## Cierre fase 12.6 y siguiente fase

- [x] Validacion local del candidato core/minimal.
- [x] Aprobacion del mantenedor.
- [ ] CI final del registro documental.
- [ ] Merge y comprobacion de contenido funcional.
- [ ] Fase 13: instalacion en Indie Game Studio.
- [ ] Fase 14: diseno y desarrollo de Dungeon Architect.
