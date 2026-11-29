# Reporte de fase 10.3: Control de presupuesto

Documento sintético generado de forma determinista. No incluye registros completos.

## 1. Número de fase y objetivo

Fase 10.3: Control de presupuesto

Objetivo: Aplicar el presupuesto a la admisión de ejecutores con datos observados, reservas persistentes y checkpoint.

## 2. Resumen ejecutivo

- Admisión serializada. Un ejecutor por defecto en toda la fase, con límites de fase, sesión y perfil por sesión.
- Conciliación desde los transcripts. Avisos al 50 % y 75 % y checkpoint numérico persistente al 90 %.
- Codex CLI ofrece consumo de turno al completarse. Objetivo de 5.000 tokens sin caché más salida de esta sesión: no medido.

## 3. Estado inicial y estado final

**Estado inicial:**
- PR 11, feat/token-optimization, base 93a9c01. El guard comprobaba reservas sin persistirlas antes del inicio y aplicaba el máximo de dos como valor efectivo.

**Estado final:**
- Efectivo en hooks: bloqueo serializado de nuevas delegaciones, reservas, límites de ejecutores, identidad y edición directa del orquestador identificado.
- Preventivo: instrucciones de rol para planificar y delegar la implementación, checkpoint de progreso y protección de patrones de shell. El checkpoint guarda umbral, límite y uso.
- Informativo: consumo principal y ejecutores por modelo, avisos y consumo Codex al cierre del turno.
- No soportado por el flujo revisado: techo duro durante un turno, cancelación por presupuesto y clasificación semántica de comandos del orquestador.

## 4. Componentes implementados

- MODEL_POLICY, guard de modelos, tracker de uso, guards de archivos y comandos y registro de hashes. Contador común y lanzador existentes.

## 5. Archivos creados y modificados

Creados:
No registrado en la evidencia disponible.

Modificados:
- .claude/hooks/*.py (cuatro hooks), MODEL_POLICY.json, scripts/model_policy.py y scripts/hub.py
- registry/HOOK_REGISTRY.json, pruebas de hooks y documentación de fase

## 6. Versiones y dependencias

No registrado en la evidencia disponible.

## 7. Comandos relevantes ejecutados

- `python scripts/hub.py validate`: Pasó. Hashes externos omitidos por submódulos sin inicializar.
- `python scripts/hub.py check-docs --base origin/main`: Pasó contra el historial del PR. Se revisaron también WORK_LOG y CHANGELOG en el diff local.
- `python scripts/hub.py report check`: Pasó tras render y latest.
- `git -c core.safecrlf=false diff --check 93a9c01`: Pasó.

## 8. Resultados reales de pruebas

| Prueba | Estado | Evidencia |
|---|---|---|
| python -m unittest tests.test_model_guard tests.test_token_usage tests.test_own_hooks tests.test_bootstrap | ✅ pasó | 52 pruebas focalizadas. Lanzamiento simulado, sin sesiones de Claude. |
| python -m unittest discover -s tests | ✅ pasó | 165 pruebas en la ejecución final, incluidos proyectos instalados. |

## 9. Evidencia de funcionamiento

- codex.cmd --version: codex-cli 0.172.0. codex.cmd exec --help muestra --json.
- El [esquema oficial de codex exec](https://github.com/openai/codex/blob/main/codex-rs/exec/src/exec_events.rs) emite usage en turn.completed. Entrada sin caché más salida se calcula como input_tokens - cached_input_tokens + output_tokens, con los tokens de razonamiento incluidos en la salida. El evento carece de desglose por agente.
- Consumo principal de esta sesión: no medido. Ejecutores: ninguno. No se inició Claude ni otro turno de Codex para obtener telemetría.

## 10. Riesgos y hallazgos de seguridad

- Los ejecutores en marcha pueden consumir más que su reserva antes del siguiente evento. Sin transcript de agente ni confirmación de terminación, el guard conserva la reserva.
- Metadatos históricos sin perfil siguen imputándose a fase y sesión. Los datos de uso ausentes no permiten reconstruir retrospectivamente el perfil.
- Los guards operan dentro del runtime gestionado. El control de edición depende de la identidad del hook y no cubre scripts arbitrarios.

## 11. Decisiones técnicas y justificación

- Reusar el ledger y el contador estándar: Conserva presupuestos históricos, pesos y compatibilidad de instalación sin dependencias nuevas.
- Aplicar el límite por perfil y sesión: El nombre del perfil permite atribuir uso observado y reservas antes del siguiente lanzamiento.
- Conservar pendientes sin confirmación: Evita liberar cupos de ejecuciones cuyo estado se desconoce. Un operador puede liberar un intento concreto que confirmó como no iniciado.

## 12. Consumo de tokens por agente y modelo

No registrado en la evidencia disponible.

## 13. Costos medidos

No registrado en la evidencia disponible.

## 14. Duración de la fase

No registrado en la evidencia disponible.

## 15. Problemas encontrados y soluciones

- La regeneración local del registro omitió las entradas de submódulos ausentes.: Se preservó el inventario base y se actualizaron los cuatro hashes propios. validate verificó el resultado.
- Las primeras pruebas usaban el contrato previo y simulaban nuevas delegaciones con reservas aún abiertas.: Se actualizaron los fixtures para representar el fin de cada ejecución y se añadió una prueba de carrera entre sesiones.

## 16. Componentes pendientes

- Verificación de hooks en una sesión real de Claude fuera de este alcance.
- Consumo de la sesión actual en tiempo real no medido.

## 17. Decisiones que requieren autorización

No registrado en la evidencia disponible.

## 18. Commits, Pull Requests y enlaces

**Commits:**
- Base 93a9c01

**Pull Requests:**
- PR 11

**Enlaces:**
No registrado en la evidencia disponible.

## 19. Recomendación para la siguiente fase

Entrega de la fase 10.3 para revisión.
