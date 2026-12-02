# Reporte de fase 12.2: Aislamiento de la verificación de hooks

Documento sintético generado de forma determinista. No incluye registros completos.

## 1. Número de fase y objetivo

Fase 12.2: Aislamiento de la verificación de hooks

Objetivo: Ejecutar verify repetidamente sin modificar el presupuesto del proyecto objetivo.

## 2. Resumen ejecutivo

- verify ejecutaba model_guard con CLAUDE_PROJECT_DIR apuntando al proyecto real. La primera prueba reservaba researcher en hooks-verify. La segunda alcanzaba el límite de concurrencia y devolvía benign_exit=2.

## 3. Estado inicial y estado final

**Estado inicial:**
- Rama integration/game-studio-core, base e38002f, PR 12. El diagnóstico de laboratorio confirmó que los hashes de los hooks originales coincidían con el Hub.

**Estado final:**
- verify comprueba registros y hashes en origen y ejecuta las copias con cwd y CLAUDE_PROJECT_DIR en un proyecto temporal.
- REAL_LAUNCH_APPROVED = False.

## 4. Componentes implementados

- Gestor de hooks, registro instalado, política local y pruebas con proyectos temporales.

## 5. Archivos creados y modificados

Creados:
No registrado en la evidencia disponible.

Modificados:
- scripts/hooks_manager.py
- tests/test_hooks_manager.py
- docs/CHANGELOG.md
- docs/QUALITY_REPORT.md
- docs/WORK_LOG.md
- docs/reports/LATEST_REPORT.md

## 6. Versiones y dependencias

- Base e38002f.

## 7. Comandos relevantes ejecutados

- `python -m unittest tests.test_hooks_manager tests.test_model_guard tests.test_token_usage -q`: 45 pruebas aprobadas en 93.380 s.
- `python -m unittest tests.test_hooks_manager.HooksInstallTests.test_verify_preserves_existing_budget -q`: Aprobada con el fixture final.
- `python scripts/hub.py validate`: Salida 0. Comprobaciones externas y ECC omitidas por submódulos sin inicializar.
- `python -m unittest discover -s tests -q`: 190 pruebas aprobadas en 264.988 s.
- `python scripts/hub.py report render --data docs/reports/data/PHASE_12_2.json y python scripts/hub.py report latest`: Reporte determinista de 19 secciones e índice apuntando a 12.2.
- `python scripts/hub.py report check y git diff --check`: Comprobaciones sin errores. Se revisaron también los dos archivos nuevos.

## 8. Resultados reales de pruebas

| Prueba | Estado | Evidencia |
|---|---|---|
| Aislamiento, registro, integridad y política | ✅ pasó | 45 pruebas focalizadas. La regresión con el ledger preexistente también pasó con el fixture final. |
| Suite completa | ✅ pasó | 190 pruebas aprobadas en 264.988 s. |

## 9. Evidencia de funcionamiento

- Regresiones para dos corridas consecutivas con ledger existente y ausente, hash de un archivo de soporte, registro SubagentStop y política local.
- Consumo de la sesión principal de entrada sin caché más salida no medido. Cero ejecutores adicionales.

## 10. Riesgos y hallazgos de seguridad

- El caso benigno de model_guard requiere el perfil researcher instalado y permitido por la política local.
- Los submódulos externos y ECC no están inicializados en este checkout.

## 11. Decisiones técnicas y justificación

- Copiar sólo los hooks comprobados y las entradas del caso de model_guard.: Reproducir la configuración instalada sin importar reservas ni consumo al proyecto temporal.

## 12. Consumo de tokens por agente y modelo

No registrado en la evidencia disponible.

## 13. Costos medidos

No registrado en la evidencia disponible.

## 14. Duración de la fase

Duración total no medida.

## 15. Problemas encontrados y soluciones

No registrado en la evidencia disponible.

## 16. Componentes pendientes

- Revisión y commit local por el mantenedor.

## 17. Decisiones que requieren autorización

- Corrección local de verify y pruebas automatizadas. Laboratorio existente e indie-game-studio fuera del alcance.

## 18. Commits, Pull Requests y enlaces

**Commits:**
- e38002f (base)

**Pull Requests:**
- PR 12

**Enlaces:**
No registrado en la evidencia disponible.

## 19. Recomendación para la siguiente fase

Cierre de fase 12.2. Para revertir la corrección, revertir el eventual commit de esta fase.
