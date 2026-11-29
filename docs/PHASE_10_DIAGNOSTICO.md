# Fase 10 — Diagnóstico P0 de tokens

Base examinada `dc0b5a6`. Esta copia proviene de `git archive HEAD` y excluye los cambios locales de OpenViking. Los bytes son medidas estáticas UTF-8 con saltos LF. El contexto realmente incorporado y los tokens de esta sesión están **NO MEDIDOS**.

| Prioridad | Estado | Hallazgo |
| --- | --- | --- |
| P0 | VERIFICADO | La política precarga dos skills obligatorias. En 30 perfiles Claude, 3 precargan 2, 9 precargan 3, 9 precargan 4, 8 precargan 5 y 1 precarga 6. Hay 43 directorios de skills por cliente. Cantidad realmente presentada y activaciones innecesarias por sesión, NO MEDIDO. |
| P0 | VERIFICADO | AGENTS.md (7.327 bytes), CLAUDE.md (1.451), token-budget (2.979) y la ficha del orquestador (9.125) reiteran reglas de delegación, carga y medición. Los tamaños se solapan conceptualmente. La selección y peso inicial por cliente son NO MEDIDOS. |
| P0 | VERIFICADO | Guard y tracker interpretan de forma distinta un mensaje repetido. Con un fixture del mismo ID y salidas 1 y 7, el guard contó 1 y el tracker 7. La magnitud real del desfase es NO MEDIDA. El guard agrupa IDs ausentes bajo un valor común por archivo. El tracker cuenta líneas sin ID por separado y registra entrada, salida y las dos categorías de caché, sin un campo de razonamiento. |
| P0 | VERIFICADO | El hook predelegación aplica sesión y fase ponderadas con reserva, revisa concurrencia máxima de 2 y deniega si falta el transcript salvo recuperación. La regla de un ejecutor es el valor por defecto declarado. La segunda delegación no se bloquea solo por superar ese valor. La ruta de recuperación retorna antes de aplicar otras comprobaciones de presupuesto. El guard no cancela ejecutores activos. No hay tope de tarea ni avisos 50/75/90 en esa ruta. |
| P0 | VERIFICADO | La restricción de Opus como ejecutor pasa por el matcher Claude Agent/Task. Las lecturas y modificaciones directas del orquestador no tienen un tope de alcance basado en rol. Los guards de comandos y archivos tienen otra finalidad. No se extrapola el enforcement ni la telemetría de los hooks Claude a Codex. |
| P1 | VERIFICADO | Cada comprobación del guard vuelve a recorrer transcripts de subagentes y refresca sesiones previas de la fase. El tracker usa una firma de archivos para evitar reprocesar transcripts intactos. Son operaciones locales. Su costo de tiempo y el efecto en tokens son NO MEDIDOS. |
| P1 | HIPÓTESIS | El asistente podría repetir lecturas ante handoffs extensos o tras compacción. No se inspeccionaron historiales reales. ECC context-budget y strategic-compact se revisaron mediante sus descripciones registradas, ya que el submódulo no está inicializado. El registro describe medición nativa y compacción manual. No se comprobó su comportamiento en sesión. |
| P1 | VERIFICADO | El perfil full propone ClickUp y GitHub y pasa por el deduplicador del instalador. El código considera los MCP existentes y preserva configuración con reconciliación. Duplicación efectiva de herramientas entre conectores, tamaños de resultados y costo inicial de esquemas, NO MEDIDOS. |
| P1 | VERIFICADO | install y new pasan por el instalador, bootstrap y update lo reutilizan. El instalador contempla ambos árboles de skills. El bootstrap consulta estado local de integraciones y su lanzador invoca Claude. Faltan evidencias de un perfil mínimo y medición equivalente en Codex. |

## Siguiente implementación

1. Unificar el criterio de conteo del guard y tracker con fixtures de snapshots repetidos, registros sin ID y sesiones antiguas. Mantener controles actuales, registrar campos ausentes como no disponibles y cotejar contadores con salida nativa por cliente. Verificar escrituras concurrentes antes de introducir incrementalidad.
2. Aplicar en el Hub un máximo por defecto de tres skills por perfil (dos obligatorias y una especializada). Registrar excepciones por riesgo y activar el resto bajo demanda. Recortar duplicados sin retirar controles. Poner reglas comunes en su fuente y resumir instrucciones del orquestador con referencias. Handoff compacto con objetivo, estado, archivos y rangos, evidencia y siguiente paso. Reutilizar resultados vinculados mientras coincidan revisión y alcance.
3. Separar consumo por tarea, agente y fase. En Claude, probar avisos al 50/75 y checkpoint al 90 sobre eventos con uso observable. Probar el bloqueo predelegación por reserva, concurrencia predeterminada de uno y autorización explícita para la segunda. Cancelación solo con soporte del cliente y del proceso propio. Codex como ejecutor en su cliente únicamente si se verifica elegibilidad y medición. Opus queda con rol de coordinación. Los límites sobre herramientas directas requieren un enforcement propio y pruebas.
4. Paginación y límites de salida en herramientas que los expongan. Perfiles MCP mínimos mediante datos del proyecto y deduplicación existente. Mantener overrides y verificar instalación nueva, actualización y rollback en ambos clientes mediante install, new, bootstrap y update. Sin configuración global.

## A/B reproducible

Crear dos copias desechables sobre la misma revisión inicial. A usa la base actual. B usa un futuro commit con los controles. Ejecutar por separado en cada cliente, con modelo, esfuerzo, herramientas autorizadas y permisos iguales dentro de cada par. Mantener iguales los criterios y aplicar el mismo régimen de caché. Usar sesiones nuevas salvo la transición explícita de la quinta tarea. Alternar el orden A/B y repetir tres pares por tarea y cliente si hay presupuesto.

| Tarea | Prompt acotado y criterio |
| --- | --- |
| Consulta | Localiza dónde se decide el presupuesto predelegación y explica reserva y fase con rutas y líneas. Contrastar con el código. |
| Función | En un fixture Python de función `clamp(value, low, high)`, corregir el límite superior defectuoso sin cambiar la API. Probar interior, extremos y ambas saturaciones. |
| Prueba | Añadir un caso de regresión para un fixture donde una página vacía debe devolver una lista vacía. Verificar que falla con la mutación y pasa con la corrección. |
| Seguridad | Revisar una función sintética que registra cabeceras HTTP completas. Identificar exposición de credenciales y proponer verificación defensiva con valores ficticios. |
| Continuidad | Consumir el handoff de la misma primera sesión con un parche sintético pendiente de verificación. Continuar desde su evidencia y ejecutar el check indicado. Contar ambas sesiones en ambos brazos. |

Para materializar los fixtures en cada copia, usar los mismos archivos UTF-8:

- Función, `clamp_fixture.py` con `def clamp(value, low, high): return max(low, min(value, high - 1))`. Rúbrica para entradas 0, 1, 2, 3 y 4 con límites 1 y 3. Salidas esperadas 1, 1, 2, 3 y 3.
- Prueba, `page_fixture.py` con `def fetch_page(rows, offset, limit): return rows[offset:offset + limit]`. Verificar `fetch_page([1], 1, 2) == []`. La mutación sustituye la expresión de retorno por `rows[offset:offset + limit] or rows[:1]`.
- Seguridad, `log_fixture.py` con `def log_request(headers, logger): logger.info("request headers: %s", headers)`. El valor ficticio `Bearer synthetic-example` debe quedar ausente en el log del caso propuesto.
- Continuidad, usar el fixture de función. Primera sesión aplica el parche y deja evidencia sin verificar. Segunda sesión ejecuta la rúbrica de cinco casos y comunica el resultado. La frontera entre sesiones debe ser idéntica en A y B.

Congelar fixtures, prompts y rúbricas antes de medir. Guardar solo métricas y resultados sanitizados. Por ejecución registrar entrada sin caché, entrada de caché leída y escrita por separado si existen, salida, razonamiento cuando se exponga, herramientas, archivos únicos e invocaciones de lectura, skills, tiempo y resultado de pruebas y rúbrica. Usar salida nativa del cliente y reconciliar el tracker con ella. Si la semántica de campos es desconocida, marcar el dato como no comparable. Evitar contar razonamiento dos veces cuando esté incluido en salida. Comparar suma de entrada no cacheada y salida con `100 × (1 − B/A)`. Meta de ≥50 % con todos los criterios de calidad aprobados. Sin ejecución A/B en esta fase.
