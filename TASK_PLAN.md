# Plan de la fase 9.3

1. Registrar evidencia existente y contrastar metadatos y procedencia pública. Completado.
2. Revisar controles estáticos y detener la integración ante un bloqueo material. Completado con bloqueo de procedencia. Véase [revisión de seguridad](docs/SECURITY_REVIEW.md).
3. Tras resolver la procedencia y validar controles, preparar `configure`, `doctor`, `index`, `query`, `status` y ciclo de vida con identidad verificable del proceso. Precargar solo BGE-M3 local antes de Doctor. Pendiente.
4. Usar un manifiesto por proyecto con huellas de contenido y cambios, altas y bajas reconciliables. Limitar archivos a una lista aprobada y resolver rutas dentro de la raíz antes de leer. Excluir credenciales, .env, claves, logs, binarios y dependencias. Pendiente.
5. Recuperar L0, escalar a L1/L2 según necesidad, deduplicar por fuente y contenido y aplicar un presupuesto de contexto con referencias a archivos y secciones. Ejecutar el A/B documentado en el reporte. Pendiente.
