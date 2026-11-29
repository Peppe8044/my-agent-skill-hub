# Plan de fase 6

1. Confirmar CLI, autenticación, árbol Git y descubrimiento de instrucciones y skills.
2. Añadir la configuración nativa y entregarla mediante el instalador existente.
3. Verificar herencia, preservación local y ejecución en solo lectura. Documentar los controles por runtime y el contrato de traspaso.
4. Registrar la evidencia, generar el reporte de fase y abrir el PR sobre la rama de integración de memoria.

## Fase 6.1

1. Revisar la CI y reproducir el fallo en Windows.
2. Ajustar los datos de prueba al formato del controlador y comprobar la herencia del TOML en los cuatro flujos del instalador.
3. Comprobar GitHub y ClickUp con el acceso disponible. Dejar preparado el contrato de traspaso de solo lectura a Codex CLI.
4. Ejecutar los controles locales y publicar en la rama del PR #7 si el sandbox permite escribir metadatos de Git y usar la red. Registrar la CI y los bloqueos en el reporte de fase.
## Fase 6.2

- [x] Trasladar los dos fixtures del presupuesto y probar el árbol del PR #6 de forma aislada.
- [x] Revisar el apagado de Agent Memory, recortar el entorno y probar un PID ajeno en Windows.
- [x] Configurar MCP nativos en el instalador y comprobar que Codex carga los tres endpoints desde un proyecto confiable.
- [x] Añadir configuración explícita de Agent Memory sin hooks.
- [ ] Publicar ambos cambios y verificar sus checks.
- [ ] Confirmar la parada del motor vivo con lectura CIM y repetir las tres lecturas por Codex nativo tras resolver credenciales y transporte.

## Fase 6.3

- [x] Reutilizar la evidencia de conectividad aprobada y priorizar GitHub en `codex_apps`.
- [x] Entregar el lanzador optativo con DPAPI, la guía MCP y el diagnóstico sin Claude.
- [ ] Actualizar el PR #7 sobre la rama del #6 y comprobar sus checks.
- [ ] Demostrar la parada real del motor en Windows con verificación de identidad y los tres listeners cerrados.
- [ ] Con la parada segura y CI verificadas, fusionar primero #6, retargetear #7 a `main` y verificar los checks del nuevo destino.

## Fase 6.4

- [x] Confirmar HEAD, estado inicial y gitlink. Leer en GitHub los archivos fijados de Compose y la ruta de parada.
- [x] Registrar evidencia Windows previa, hallazgos de seguridad, recuperación del incidente y reconciliación en un clon paralelo.
- [ ] Ejecutar revisión independiente con el perfil autorizado y resolver los hallazgos de parada antes de preparar la fusión.
