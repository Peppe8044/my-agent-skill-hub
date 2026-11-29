# Excepciones a procesos (aprobación explícita del usuario)

No hay excepciones autorizadas.

Para cada excepción solicitada, registrar:
- Fecha y persona que autoriza expresamente.
- Regla exacta y tarea/proyecto afectados.
- Justificación, alcance, vencimiento.
- Riesgo conocido y controles compensatorios.
- Resultado y fecha de cierre.

Nunca usar este documento para autorizar publicación de secretos, acceso productivo no aprobado o resultados inventados.
## 2026-11-28 — Fase 5 (HUB-014): revisión de seguridad no ejecutada
- **Regla:** paso 5 del orquestador. Un cambio de alto riesgo (código externo, MCP, servicio local) requiere security-reviewer.
- **Justificación:** el ejecutor P5-T1 consumió 827 116 tokens ponderados según su transcripción (126 243 según el harness), por encima del presupuesto de 50 000 ponderados de la fase. Opus no sustituye al revisor.
- **Controles compensatorios:**
  - Servicio solo en 127.0.0.1, claves de proveedores eliminadas del entorno y secreto fuera de `.mcp.json`.
  - Sin hooks de captura y sin cambios globales (HOME redirigido al proyecto).
  - `stop` limitado a los PID del proyecto.
  - 13 pruebas unitarias y pruebas en vivo.
- **Vencimiento:** antes de fusionar el PR de la fase 5, con autorización del owner para el presupuesto de la revisión.
- **Estado:** abierta.
- **Actualización 2026-11-28 (sesión 2):** sigue abierta. La delegación quedó bloqueada por presupuesto agotado (827 116 frente a 50 000); la ampliación local de 50 000 autorizada no tiene mecanismo de aplicación. El PR #6 no se fusiona.
- **Actualización 2026-11-28 (fase 5.1):** sigue abierta. Se corrigió la identidad de procesos (P5-T4 código), pero la revisión de seguridad no se delegó: una sola ejecución de Sonnet consumió 191 812 ponderados frente a los 50 000 de la fase. PR #6 sin fusionar.
- **Actualización 2026-11-28 (fase 6.4):** abierta y bloqueante antes de fusionar. El perfil del repositorio exige el rol independiente `security-reviewer` con Sonnet explícito y las skills definidas en `.claude/agents/security-reviewer.md`. Esta sesión Codex opera con un ejecutor directo y carece de ese perfil y modelo de delegación. La ejecución de Claude está excluida por el mantenedor. La sesión principal revisó el proveedor fijado y documentó hallazgos abiertos. El ciclo Windows aportado resuelve la verificación funcional pendiente. No hay dispensa nueva ni resultado de revisión independiente. [Evidencia de fase 6.4](SECURITY_REVIEW.md#fase-64)
