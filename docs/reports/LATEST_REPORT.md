Copia de PHASE_10_1_REPORT.md

# Reporte de fase 10.1: Contador compartido y precarga de skills

Documento sintético generado de forma determinista. No incluye registros completos.

## 1. Número de fase y objetivo

Fase 10.1: Contador compartido y precarga de skills

Objetivo: Unificar el consumo observado por los hooks y limitar la precarga de perfiles Claude.

## 2. Resumen ejecutivo

- Fase 10.1.1 del PR 11. El fixture de instalación externa incluye token_usage.py y el verificador ejecuta model_guard.py como punto de entrada. Pasaron 30 pruebas afectadas y las 159 de la suite completa.
- Ambos hooks contabilizan 7 tokens de salida para los dos snapshots 1 y 7 del mismo mensaje.
- 30 perfiles Claude, ninguno con más de tres skills. Las 43 skills siguen disponibles en ambos árboles.

## 3. Estado inicial y estado final

**Estado inicial:**
- 115 referencias, 18 perfiles por encima de tres, 187.644 bytes de contenido de skills precargadas.

**Estado final:**
- 87 referencias (−24,35 %), cero perfiles por encima de tres, 165.840 bytes (−11,62 %). Estimación bytes ÷ 4 de 46.911 a 41.460 tokens (−11,62 %).

## 4. Componentes implementados

- Contador de snapshots acumulativos de Claude por ID y transcript. El valor explícito más reciente de cada campo sustituye al anterior. Un campo omitido mantiene la última observación. Registros históricos sin ID se tratan por línea.
- Razonamiento explícito de primer nivel o detalles de salida, registrado aparte cuando existe. Se conserva la salida total como importe ponderado y no se suma razonamiento adicional.
- Bloqueo por archivo de estado, reemplazo atómico y actualización del registro de hooks. Presupuestos y pesos conservados.
- Perfiles con dos skills obligatorias y una especialidad como máximo. Los controles adicionales se aplican bajo demanda.

## 5. Archivos creados y modificados

Creados:
- .claude/hooks/token_usage.py
- tests/test_token_usage.py
- docs/reports/data/PHASE_10_1.json
- docs/reports/PHASE_10_1_REPORT.md

Modificados:
- model_guard.py y usage_tracker.py bajo .claude/hooks
- 18 perfiles fuente en agents/ y 18 copias Claude
- scripts/hub.py, scripts/project_install.py y scripts/hooks_manager.py
- Registro y decisiones de hooks, pruebas del guard e instalador
- docs/WORK_LOG.md, docs/CHANGELOG.md y docs/reports/LATEST_REPORT.md

## 6. Versiones y dependencias

- Biblioteca estándar Python y formato JSONL existente.

## 7. Comandos relevantes ejecutados

- `python -m unittest discover -s tests -p test_model_guard.py`: 19 OK
- `python -m unittest discover -s tests -p test_token_usage.py`: 4 OK
- `python -m unittest discover -s tests -p test_project_install.py`: 15 OK antes de añadir una prueba, incluida la verificación de perfiles core y full
- `python -m unittest tests.test_project_install.InstallTests.test_upgrade_updates_managed_profile_and_keeps_demand_skills`: 1 OK
- `python scripts/hub.py sync`: 86 copias sincronizadas sin cambios de contenido
- `python scripts/hub.py validate`: PASS. Hashes de submódulos externos y ECC omitidos por falta de inicialización.
- `git diff --check`: correcto

## 8. Resultados reales de pruebas

| Prueba | Estado | Evidencia |
|---|---|---|
| Regresión 1 frente a 7 y actualizaciones parciales | ✅ pasó | Los dos hooks cuentan 7. Los 4 tokens de razonamiento informados no se suman al presupuesto. |
| Escrituras concurrentes y migración de perfil gestionado | ✅ pasó | Estado de dos sesiones conservado, cuatro procesos del tracker publican un único conteo y el perfil gestionado se actualiza. |
| Ahorro real de tokens o cuota | ➖ no medido | No se ejecutó Claude ni un A/B de clientes. |

## 9. Evidencia de funcionamiento

- Método reproducible. Tomar para cada perfil el bloque skills de su frontmatter. Usar git show HEAD:ruta contra la copia editada. Contar una referencia por skill y sumar los bytes UTF-8 de skills/<nombre>/SKILL.md una vez por referencia, convirtiendo CRLF a LF. Dividir los bytes por cuatro para estimar tokens. El cálculo excluye descripciones de catálogo, instrucciones de agente y contexto añadido por el cliente.
- Checkpoint: cambios separados en ramas locales basadas en main. Publicaci?n y PR draft pendientes de autenticaci?n GitHub.
- Checkpoint: instalaci?n full nueva y actualizaci?n local sin acceso remoto. Ambos hooks CLI cargaron el m?dulo compartido desde el proyecto instalado.

## 10. Riesgos y hallazgos de seguridad

- Registros sin ID carecen de identidad para deduplicar. El cálculo usa snapshots acumulativos de Claude, sin inferir razonamiento cuando el dato falta. La prueba no mide clientes ni cuota.

## 11. Decisiones técnicas y justificación

- Último campo informado por mensaje: Los snapshots describen el mismo mensaje acumulado. Sumar 1 y 7 duplicaría su salida y usar 1 ignoraría la actualización.

## 12. Consumo de tokens por agente y modelo

No registrado en la evidencia disponible.

## 13. Costos medidos

No registrado en la evidencia disponible.

## 14. Duración de la fase

No medida.

## 15. Problemas encontrados y soluciones

No registrado en la evidencia disponible.

## 16. Componentes pendientes

- Telemetría exacta de esta sesión no disponible. No se inició otro hito de optimización.

## 17. Decisiones que requieren autorización

No registrado en la evidencia disponible.

## 18. Commits, Pull Requests y enlaces

**Commits:**
No registrado en la evidencia disponible.

**Pull Requests:**
No registrado en la evidencia disponible.

**Enlaces:**
No registrado en la evidencia disponible.

## 19. Recomendación para la siguiente fase

Conservar estos controles y medir su impacto mediante el A/B autorizado en una sesión posterior.
