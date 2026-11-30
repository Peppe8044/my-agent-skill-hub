# ADR 0008 — Delegacion cooperativa a Codex

Estado: decision de arquitectura aplicada en 11.2. Activacion real pendiente de
revision de seguridad y aprobacion explicita del mantenedor.

Opus entrega una tarea con UUID a la CLI del Hub. El lanzador Codex y el hook
Claude leen y actualizan el mismo estado de proyecto bajo el bloqueo existente.
Una reserva cuenta como cupo ocupado hasta que se concilia. El lanzador libera
el bloqueo global antes de ejecutar y conserva un bloqueo por tarea para impedir
recuperar un trabajo mientras su lanzador sigue vivo.

```text
Opus -> lanzador Hub -> ledger de proyecto <- hook Agent/Task de Claude
              |
              +-> proceso Codex -> JSONL -> uso en ledger y resumen para Opus
Operador -> recuperacion tras confirmar que los procesos terminaron
```

Se elige el lanzador central cooperativo de Python y el perfil minimal existente.
La alternativa de mediacion obligatoria requeriria un broker, una identidad
separada o retirar el shell general. La decision de 11.2 limita el control a
delegaciones administradas por Agent Hub. Los comandos generales, interpretes,
procesos iniciados fuera del Hub y modificaciones de archivos por el mismo
usuario del SO quedan fuera de esa garantia. El bloqueo serializa participantes
cooperativos de un proyecto. El Hub carece de identidad de operador separada.

Cada UUID admitido permanece en el ledger, incluso despues de recuperar o
cambiar de fase. El cupo se comparte. El presupuesto Claude sigue ponderado
segun su politica y Codex usa entrada total mas salida por fase. El ledger
desglosa entrada total, cacheada, sin cache y salida. El razonamiento incluido
en salida se cuenta una vez. Estas unidades y las cuotas de suscripcion se
mantienen independientes.

Las rutas se validan como referencias de evidencia. El acceso efectivo a
archivos depende del sandbox y del entorno. El lanzador apunta a una sesion
efimera read-only, approval never y red de herramientas cerrada. La conexion
del cliente con ChatGPT sigue siendo necesaria. Se comprueba el login existente
y se deja al cliente aplicar su almacen de credenciales.

Ante caida, timeout o telemetria desconocida se conserva la reserva y el cupo.
El operador confirma el cese de los procesos y registra uso comprobado o
imputa toda la reserva. La imputacion es un cargo administrativo que puede
diferir del uso real. La cancelacion espera al hijo directo. La terminacion
de descendientes y el comportamiento efectivo de sandbox, login y red del
binario objetivo quedan pendientes de revision.

La activacion requiere un cambio de codigo revisado. Los argumentos, variables,
politica, perfiles y excepciones de presupuesto carecen de interruptor de
activacion. Se excluyeron inferencia e infraestructura de la verificacion 11.2.
Para revertir, detener delegaciones administradas, conciliar reservas y revertir
los archivos versionados. Conservar el estado para auditoria. Una version
anterior del hook desconoce los cupos Codex y debe usarse con su lanzador cerrado.

### Evidencia posterior, fase 11.3.1

En Windows el lanzador usa un Job Object asignado antes de iniciar el
ejecutable objetivo. Cerrar el Job termina sus procesos. La revision del
binario objetivo debe confirmar compatibilidad efectiva del sandbox, la red
de herramientas y el aislamiento del almacen de autenticacion. Consultar
SECURITY_REVIEW.md antes de considerar la activacion.
