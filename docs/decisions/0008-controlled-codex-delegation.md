# ADR 0008 — Frontera para delegar a Codex

Estado: activacion bloqueada en fase 11.1.

Flujo previsto: Opus → admision confiable → Codex read-only → resultado JSONL.
La admision requiere el mismo bloqueo del ledger para reservar un slot de
ejecutor al lado de Agent/Task y un contador Codex separado. El presupuesto y
la identidad deben provenir de un canal confiable. La reserva permanece ante
caidas con resultado desconocido hasta conciliacion por el operador.

PR 7 aporta el patron de argumentos estructurados, pero su lanzador interactivo
usa workspace-write y su opcion GitHub accede a DPAPI. PR 11 ya provee el perfil
minimal y la admision Claude bajo bloqueo. Su hook Bash/PowerShell admite
comandos generales y recibe el texto anterior a su evaluacion. Incluso una
regla que bloquee el nombre del ejecutable deja rutas indirectas mediante
interpretes y scripts. El sandbox de Codex actua despues del arranque.
La garantia de mediacion obligatoria requiere otro limite de confianza.

Se descarta el lanzador invocable desde el shell para esta fase. Un broker con
identidad separada y una politica obligatoria de procesos podria mediar todo
arranque. Otra opcion es retirar el shell general de la sesion administrada
y exponer herramientas acotadas y un canal de admision separado. Ambas
opciones cambian la frontera de ejecucion. Se requiere una decision del
mantenedor antes de implementar cualquiera.

El contrato y el simulador permiten probar admision, reconciliacion y salida
sin credenciales, cambios de runtime ni inferencia. El presupuesto simulado
es local a una instancia y su alcance de rutas valida referencias de evidencia.
El aislamiento efectivo de archivos, el bloqueo compartido y la identidad de
Opus quedan pendientes. El rollback del trabajo local consiste en revertir los
archivos de fase, sin migracion ni datos de runtime.
