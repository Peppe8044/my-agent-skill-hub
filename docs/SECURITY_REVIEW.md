# Agent Memory, revisión de cierre de la fase 6.2

La revisión se limita al arranque, el estado, la parada y el acceso explícito desde Codex para el submódulo fijado en `5c9e2e6`. El almacén, el motor y su metadata pertenecen al proyecto. Los accesos locales de otros procesos con el mismo usuario y la escritura en el proyecto forman parte de la frontera de confianza.

| Hallazgo | Severidad | Cambio y evidencia |
| --- | --- | --- |
| El stop de compatibilidad del proveedor puede terminar un PID de un archivo heredado; el Hub también usaba señales de árbol o grupo con una comprobación parcial. | Alta | El Hub solo delega a la ruta Compose con metadata coherente con el proyecto. El proveedor verifica el ejecutable y la identidad de Compose antes de operar. Se eliminó la terminación auxiliar por PID, árbol y grupo del Hub. |
| El entorno heredado incluía variables ajenas, como credenciales nuevas o ajustes de red. | Media | El Hub transmite una lista de variables de sistema, fija un HOME local y desactiva telemetría, compresión automática e inyección. El puente Codex requiere un servicio saludable, fija modo proxy y no instala hooks. |
| Una respuesta HTTP exitosa puede provenir de otro programa. | Alta | Una prueba Windows lanzó un proceso Python ajeno en el puerto del proyecto, que devolvió HTTP 200 en livez. Con su PID registrado en el archivo del Hub, siguió vivo después de `memory stop`. |
| Windows administrado impide verificar la identidad de Compose. | Bloqueo de aceptación | El motor arrancó, los tres puertos observados escucharon en loopback y `status` informó `running` con health real. `Get-CimInstance Win32_Process` devolvió acceso denegado y el stop reportó `stop-incomplete` conservando estado. Se retiraron los procesos de la prueba y netstat confirmó que los puertos quedaron libres. |

La parada normal sigue pendiente en una sesión con lectura CIM. Antes de fusionar, volver a probar `configure-codex → start → status → stop → status` en un proyecto vacío y comprobar `stopped`, estado Compose retirado y puertos libres. La captura de conversaciones permanece desactivada. La ejecución de binarios fijados y el contenido del directorio del proyecto requieren un workspace confiable.

## Fase 6.3

Se mantienen corregidos los hallazgos de señalización por PID sin identidad, herencia amplia de entorno y aceptación de un listener ajeno. La fase 6.2 aporta la prueba Windows con proceso ajeno y las pruebas focalizadas cubren la negativa del Hub y la conservación del estado.

El lanzador excluye la variable del PAT del entorno hijo en modo predeterminado. El modo explícito fija el endpoint de GitHub y la cabecera de solo lectura y entrega el PAT únicamente en el entorno hijo. Se verificó la presencia del archivo DPAPI solo por metadatos.

La parada real sigue siendo un bloqueo. Windows denegó CIM incluso para el propio proceso de prueba. El adaptador fijado del proveedor necesita la ruta y la línea de comandos de Compose antes de iniciar el apagado. Se conserva esta protección y se evita iniciar una instancia que esta sesión no puede cerrar con el flujo normal.

La revisión independiente registrada en [EXCEPTIONS.md](EXCEPTIONS.md) sigue abierta. La evidencia técnica de las correcciones anteriores acredita los controles probados.
