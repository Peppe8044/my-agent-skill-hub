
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
