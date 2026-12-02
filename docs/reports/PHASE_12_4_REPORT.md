# Reporte de fase 12.4: Configuración óptima por defecto

Documento sintético generado de forma determinista. No incluye registros completos.

## 1. Número de fase y objetivo

Fase 12.4: Configuración óptima por defecto

Objetivo: Instalar core/minimal en proyectos nuevos y reservar las descargas e integraciones para selecciones explícitas.

## 2. Resumen ejecutivo

- Las altas con install, new y bootstrap usan core/minimal.
- Full y los perfiles MCP explícitos siguen disponibles. La descarga requiere --fetch con full.
- Update conserva el paquete instalado. Launch aplica el perfil de sesión guardado o explícito.
- Se verificaron 30 agentes, 43 skills y las herramientas locales de Godot.
- Pasaron 63 pruebas focalizadas y 192 en la suite completa.

## 3. Estado inicial y estado final

**Estado inicial:**
- Base 13f7a99e022d700624b398ad11e0a00fb7f10c35 en integration/game-studio-core.
- Install y bootstrap usaban full con descarga implícita. New instalaba full desde el checkout. MCP ya tenía minimal como respaldo.
- Update suponía full cuando el manifiesto carecía del paquete. Bootstrap sondeaba Agent Memory por defecto.

**Estado final:**
- Core/minimal en las altas. Full local y perfiles MCP disponibles mediante selección explícita.
- Sin descarga ni sondeo de Agent Memory por defecto.
- Conservación de archivos locales y perfiles existentes. Manifiesto con paquete ausente o inválido bloquea operaciones implícitas.
- REAL_LAUNCH_APPROVED sigue False.

## 4. Componentes implementados

- CLI y resolución de perfiles en install, new, bootstrap y update.
- Validación del endpoint registrado para reutilizar un MCP habilitado en Codex.
- Pruebas sobre proyectos temporales con clientes, Git de descarga y sondeos simulados.

## 5. Archivos creados y modificados

Creados:
- docs/reports/data/PHASE_12_4.json
- docs/reports/PHASE_12_4_REPORT.md

Modificados:
- README.md
- docs/CHANGELOG.md
- docs/INTEGRATION_BOOTSTRAP.md
- docs/PROJECT_BRIEF.md
- docs/QUALITY_REPORT.md
- docs/SECURITY_REVIEW.md
- docs/TASK_PLAN.md
- docs/WORK_LOG.md
- docs/decisions/0004-installer-mcp-dedup-and-preservation.md
- docs/reports/LATEST_REPORT.md
- scripts/bootstrap.py
- scripts/hub.py
- scripts/mcp_profiles.py
- scripts/project_install.py
- tests/test_external_install.py
- tests/test_mcp_profiles.py
- tests/test_project_install.py

## 6. Versiones y dependencias

- Python 3.13.15 en Windows.
- Se reutilizaron unittest, los registros y el generador existentes. Cero dependencias nuevas.

## 7. Comandos relevantes ejecutados

- `python -m unittest tests.test_mcp_profiles tests.test_project_install tests.test_bootstrap tests.test_external_install tests.test_inheritance tests.test_delegation`: 63 pruebas aprobadas tras corregir la aserción de descarga.
- `python -m unittest discover -s tests`: 192 pruebas aprobadas.
- `python scripts/hub.py validate`: Código 0. Las comprobaciones externas con submódulos sin inicializar se omitieron.
- `python scripts/hub.py report render --data docs/reports/data/PHASE_12_4.json`: Reporte generado con la plantilla existente.
- `python scripts/hub.py report latest`: Índice actualizado.
- `python scripts/hub.py report check`: Código 0.
- `python scripts/hub.py check-docs --base origin/main`: Código 0. Adicionalmente se verificó la presencia del ledger y del changelog en el diff local.
- `git diff --check`: Código 0.

## 8. Resultados reales de pruebas

| Prueba | Estado | Evidencia |
|---|---|---|
| Pruebas focalizadas | ✅ pasó | 63 en 218.222 s. |
| Suite completa | ✅ pasó | 192 en 281.977 s. |
| Sintaxis Python | ✅ pasó | ast.parse sobre los siete archivos Python modificados. |
| Validación del Hub y documentación | ✅ pasó | validate, report check, check-docs y diff check. |
| Verificación de hashes externos y hooks ECC | ⏳ pendiente | Submódulos sin inicializar. |
| Consumo de la sesión Codex | ➖ no medido | Sin telemetría de uso disponible para esta sesión. Sin subagentes, Claude ni inferencias de prueba. |

## 9. Evidencia de funcionamiento

- Se verificaron los manifiestos core/minimal de las tres altas y el inventario de los dos directorios de skills.
- Se verificaron full explícito, conservación de core y full, --no-fetch y submodule update --init solo ante --fetch y full.
- Launch conservó el perfil guardado con override temporal. El MCP local permaneció idéntico y un manifiesto sin paquete bloqueó el arranque.
- Los tests de delegación verificaron el bloqueo del lanzamiento real.

## 10. Riesgos y hallazgos de seguridad

- Los submódulos sin inicializar limitan la verificación de hashes externos y hooks ECC.
- El comportamiento de clientes, autenticación y políticas administradas se verificó mediante simulación local.
- La revisión independiente de seguridad sigue pendiente.

## 11. Decisiones técnicas y justificación

- Resolver el paquete en el instalador: Un único punto aplica core a altas y conserva el paquete en reinstalaciones y actualizaciones.
- Resolver MCP ausente como minimal y bloquear si el paquete no se conoce: Evitar suposiciones que puedan retirar componentes o ampliar capacidades.
- Reservar las operaciones externas a opciones explícitas: Separar la selección del paquete, la descarga, el sondeo y el perfil de sesión.

## 12. Consumo de tokens por agente y modelo

No registrado en la evidencia disponible.

## 13. Costos medidos

No registrado en la evidencia disponible.

## 14. Duración de la fase

Pruebas focalizadas finales: 218.222 s. Suite completa: 281.977 s. Duración completa de la fase no medida.

## 15. Problemas encontrados y soluciones

- La primera corrida focalizada contó un rev-parse local de ECC como descarga: Filtrar por submodule y comprobar la invocación exacta autorizada. La repetición focalizada pasó.

## 16. Componentes pendientes

- Consumo principal de entrada sin caché y salida, costo y duración total no medidos. Ejecutores delegados: ninguno.
- Validación externa de hashes de submódulos, pruebas de clientes reales y revisión independiente fuera del alcance.

## 17. Decisiones que requieren autorización

- La delegación real continúa bloqueada. Cualquier activación externa o prueba de cliente real queda sujeta a autorización.

## 18. Commits, Pull Requests y enlaces

**Commits:**
- Base 13f7a99e022d700624b398ad11e0a00fb7f10c35. Esta fase no creó commits.

**Pull Requests:**
- #12

**Enlaces:**
- https://github.com/Peppe8044/my-agent-skill-hub/pull/12

## 19. Recomendación para la siguiente fase

Fase cerrada con entrega local. No se inició otra fase.
