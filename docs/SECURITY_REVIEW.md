
## Fase 11.1

La entrada simulada valida el UUID, rutas y limites. La salida valida el turno
terminal y referencias de evidencia. Los procesos inyectados son funciones
de prueba. No se accedio a credenciales. Hallazgo bloqueante de arquitectura:
un filtro textual de Bash/PowerShell no garantiza que todo arranque de Codex
pase por admision. Ver ADR 0008. La mitigacion de esta entrega es omitir el
arranque de procesos y la integracion activa.

## Revision 11.2

Revision local de implementacion. Aprobacion para ejecucion real pendiente.

- Alto, pendiente de activacion. El mismo usuario puede iniciar procesos
  fuera del Hub o modificar componentes gestionados. La admision es
  cooperativa y el alcance se documenta en ADR 0008.
- Alto, pendiente de activacion. Comprobar sandbox, lectura del almacen de
  autenticacion desde herramientas, destinos efectivos de red y precedencia
  de configuracion en el binario objetivo. Se usa read-only, approval never,
  busqueda web desactivada, perfil minimal y verificacion de login ChatGPT.
  Las rutas de evidencia solo validan referencias. El entorno se filtra y el
  cliente conserva acceso al almacen existente para autenticarse.
- Medio, pendiente de activacion. Timeout y cancelacion terminan al hijo
  directo. Los descendientes pueden sobrevivir. Una salida superior a 2 MiB
  se descarta al leerla. El archivo temporal puede crecer durante el proceso.
  La recuperacion requiere confirmacion operativa y rechaza un lanzador vivo.
- Medio, mitigado. El ledger conserva numeros, UUID, fase y estados Codex.
  El prompt y JSONL de ejecucion pasan por archivos temporales, con limite
  de lectura para el JSONL. Se descartan stderr y diagnosticos crudos.
- La compuerta de codigo cierra el arranque antes de resolver binarios o
  consultar autenticacion. Las excepciones Claude de medicion solo operan
  sobre Claude. La revision humana debe aprobar el cambio de activacion.

Referencias tecnicas consultadas para los argumentos, sin verificar un binario
real. [Esquema de configuracion](https://raw.githubusercontent.com/openai/codex/main/codex-rs/core/config.schema.json),
[estado de login](https://github.com/openai/codex/blob/main/codex-rs/cli/src/login.rs)
y [registro de funciones](https://github.com/openai/codex/blob/main/codex-rs/features/src/lib.rs).

## Fase 11.3.1

Alcance cooperativo de ADR 0008. Activos: credenciales ChatGPT, estado del
presupuesto, espacio de trabajo y decisiones del consumidor del resultado.
Cruces de confianza: configuracion local, procesos de herramientas y JSONL
del ejecutor. La compuerta de codigo permanece cerrada.

| Severidad | Hallazgo y evidencia | Mitigacion | Riesgo residual |
| --- | --- | --- | --- |
| Alto | El hijo directo de 11.2 podia dejar descendientes activos. | Job Object Windows sin breakaway, con cierre que termina miembros. El proceso auxiliar espera una senal por stdin despues de asignarlo al Job. Fallar la asignacion impide liberar el objetivo. En POSIX se termina el grupo de procesos. | Confirmar compatibilidad con Jobs anidados y el sandbox del binario objetivo. Los servicios externos y los procesos POSIX que abandonan su grupo quedan fuera de estos mecanismos. |
| Alto | El login ChatGPT y read-only permiten que el cliente lea su almacen, y el acceso de las herramientas requiere verificacion independiente. | Entorno del cliente filtrado, herencia del shell desactivada, herramientas remotas reducidas y compuerta cerrada. | Bloquea activacion. Verificar con datos sinteticos la proteccion efectiva del almacen y sus rutas alternativas. Si el runtime no ofrece una barrera suficiente, se requiere una frontera de identidad o un mediador de credenciales. |
| Alto | Los controles CLI dependen de version, configuracion de proyecto y politica administrada. El inventario MCP es un preflight separado. | Fijar 0.172.0 y buscar el binario en rutas absolutas de PATH fuera del proyecto, usar variables permitidas, configurar approval never, forzar login ChatGPT, ignorar la configuracion de usuario y sus reglas junto con las reglas de proyecto, y restringir modelos a identificadores que empiezan con alfanumerico. Apps, plugins, hooks y delegacion deshabilitados en el comando. | Bloquea activacion. Validar contra el binario y su politica efectiva, incluidos perfil minimal, red de herramientas y sandbox Windows. Cambios de configuracion entre preflight y ejecucion siguen posibles. Las rutas absolutas de PATH dependen de la confianza en el operador y el entorno. |
| Medio | El temporal de stdout en 11.2 crecia antes de comprobar el limite. | Pipes para entrada y salida, hasta 64 KiB por solicitud y 2 MiB de salida capturada, con un byte adicional para detectar exceso. Exceso termina el arbol y conserva la reserva. Stderr del ejecutor se descarta y el preflight de login combina stderr dentro del limite. | Codex y el sistema pueden escribir logs propios. Ephemeral y history.persistence restringen persistencia de sesion e historial. Una cuota global de disco queda fuera del alcance. |
| Medio | Un saldo Codex negativo o campos JSON duplicados podian alterar el calculo compartido. | El lector comun rechaza duplicados y saldos incoherentes. El bloqueo de estado y el reemplazo atomico conservan la actualizacion cooperativa. | El mismo usuario puede sustituir el estado. El ledger carece de autenticidad criptografica y el cargo puede superar la reserva. |
| Medio | Claude y Codex compiten por los mismos cupos. | Ambos consultan y reservan bajo el mismo bloqueo de proyecto. Pruebas en ambas direcciones, incluido un lanzador separado. | Procesos fuera del Hub y distintos proyectos quedan fuera del cupo. |
| Medio | Una interrupcion o salida sin uso deja un cargo incierto. | Reserva y cupo retenidos. Recuperacion por UUID bajo bloqueo del propietario, con confirmacion de cese y uso validado o cargo por la reserva. | La confirmacion es operativa. Un cargo administrativo puede diferir del uso real. |
| Medio | Un resumen del modelo puede contener instrucciones, controles de terminal o referencias enganosas. | JSON estructurado, referencias limitadas a la tarea, resumen acotado y controles Unicode filtrados. El campo CLI se llama untrusted_summary. | La inyeccion semantica sigue posible. El consumidor debe leer el resumen como datos y comprobar las referencias antes de actuar. |

Las referencias de evidencia identifican archivos citados. El sandbox y el
entorno establecen el acceso efectivo a archivos. Read-only limita escritura.
El ajuste de red de workspace-write explicita la intencion para ese modo,
mientras el comando selecciona read-only. La red de herramientas requiere
evidencia propia. La conexion del cliente con ChatGPT sigue siendo necesaria.

En el codigo fuente de 0.172.0, el lanzador raiz antepone los overrides a exec,
MCP y login. Exec analiza -c y aplica el sandbox seleccionado por argumento.
--ignore-user-config omite config.toml de usuario y conserva CODEX_HOME.
--ignore-rules omite reglas de usuario y proyecto. La documentacion upstream
distingue requisitos administrados y configuracion local. El preflight
de login carga su propia configuracion antes de comprobar ChatGPT. Validar
que el backend de credenciales seleccionado por exec concuerda con el de login.

Fuentes primarias: [CLI raiz](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/cli/src/main.rs),
[argumentos exec](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/exec/src/cli.rs),
[carga exec](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/exec/src/lib.rs),
[esquema](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core/config.schema.json),
[login](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/cli/src/login.rs).

El cargador puede cargar configuracion de proyecto aunque se omita la de
usuario. La configuracion administrada prevalece sobre los overrides CLI.
[Cargador 0.172.0](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/config/src/loader/mod.rs).

[Job Objects en Windows](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects).


## Fase 12.1

| Hallazgo | Control aplicado | Riesgo residual |
| --- | --- | --- |
| PR 7 habilitaba red y entradas MCP en configuraciones antiguas | Plantilla local sin servidores, Apps y plugins desactivados y red de herramientas desactivada. El arranque independiente conserva el preflight de PR 11 y fija sandbox y aprobaciones por CLI | Efectividad del sandbox, red y credenciales pendiente de prueba en el runtime Codex |
| Un TOML o un archivo Pixel Art existente puede pertenecer al proyecto | El instalador valida destinos y usa hashes, manifiesto, respaldos y propuestas en incoming | El operador debe reconciliar conflictos antes de lanzar. Los archivos del demo se editan en una copia |
| PR 8 identifico permisos amplios incluso en el modo MCP reducido | Godot se usa por CLI local. El perfil MCP minimal se conserva | El motor ejecuta los scripts del proyecto. La verificacion usa el demo versionado |
| Pillow se declara como dependencia del flujo Pixel Art | Se conserva el pin de PR 9 y la instalacion queda a cargo del proyecto. El Hub copia archivos y la herramienta valida formato, dimensiones y alfa | La sesion usa el Pillow existente para la prueba funcional. El pin requiere una prueba en un entorno autorizado |

`REAL_LAUNCH_APPROVED = False`. Se preserva el bloqueo de la delegacion
cooperativa de PR 11. Los riesgos pendientes del ADR 0008 siguen abiertos.

## Fase 12.4

- Configuracion de confianza delimitada por el paquete instalado y el perfil MCP seleccionado. Un paquete ausente o desconocido detiene update y launch antes de escribir o iniciar el cliente. Un perfil MCP ausente usa minimal.
- Las altas por defecto omiten la descarga y el sondeo de Agent Memory. Codex comprueba el endpoint del registro antes de reutilizar un servidor habilitado con el mismo nombre.
- Riesgo residual. Los perfiles con acceso externo requieren endpoints y autenticacion revisados por el operador. El cliente directo y las politicas administradas conservan sus reglas. La revision independiente y las pruebas de clientes reales siguen pendientes.
