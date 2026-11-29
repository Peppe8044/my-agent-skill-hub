# Reporte de fase 09.4: Procedencia de OpenViking 0.5.6

Documento sintético generado de forma determinista. No incluye registros completos.

## 1. Número de fase y objetivo

Fase 9.4: Procedencia de OpenViking 0.5.6

Objetivo: Conciliar el pin externo con el wheel oficial sin modificar el laboratorio.

## 2. Resumen ejecutivo

- CONDICIONAL. La release y el contenido del wheel instalado respaldan el nuevo pin como referencia de auditoría. El gitlink requiere aplicación por el mantenedor y la activación sigue pendiente.

## 3. Estado inicial y estado final

**Estado inicial:**
- Gitlink 600babf130a8dcb1b2ec811e8211c582ca0ae83b. Submódulo sin inicializar.

**Estado final:**
- Candidato 831ad81f5838d3502812a48bbec2e1d2930ed13c registrado. Gitlink y entorno existentes intactos.

## 4. Componentes implementados

- Comparación Git, cotejo del wheel con el laboratorio y consulta de 326 versiones a OSV.

## 5. Archivos creados y modificados

Creados:
- docs/reports/data/PHASE_09_4.json
- docs/reports/PHASE_09_4_REPORT.md

Modificados:
- registry/integrations.json
- docs/SECURITY_REVIEW.md
- docs/EXTERNAL_INTEGRATIONS.md
- docs/WORK_LOG.md
- docs/reports/LATEST_REPORT.md

## 6. Versiones y dependencias

- OpenViking 0.5.6 (Windows x64 ABI3), SDK 0.1.21, LiteLLM 1.103.10, Scrapy 2.20.0.

## 7. Comandos relevantes ejecutados

- `git ls-remote (OpenSSL, refs/tags/v0.5.6)`: 831ad81f5838d3502812a48bbec2e1d2930ed13c
- `git rev-list --left-right --count 600babf...831ad81`: 111 / 0
- `git diff --shortstat 831ad81..600babf`: 1309 archivos, 66893 inserciones y 56144 eliminaciones
- `Python estándar: urllib, zipfile y hashlib`: Sujeto y SHA-256 concordantes, 1841 archivos instalados coincidentes
- `OSV querybatch`: 326 distribuciones, una coincidencia
- `python scripts/hub.py report render / latest / check`: informe y puntero generados, chequeo correcto
- `python scripts/hub.py validate`: PASS con submódulos externos sin inicializar

## 8. Resultados reales de pruebas

| Prueba | Estado | Evidencia |
|---|---|---|
| Artefacto, tag y procedencia publicada | ✅ pasó | Se cotejó el SHA-256 medido con los metadatos y el sujeto de la atestación validada por PyPI. |
| Cotejo parcial de la instalación | ✅ pasó | 1841 archivos iguales, cero ausentes y cero distintos dentro del alcance. |
| Consulta de avisos | ✅ pasó | Scrapy 2.20.0 devuelve PYSEC-2017-83. No hubo resultados OSV para OpenViking, SDK ni LiteLLM en las versiones instaladas. |
| Controles de ejecución | ⏳ pendiente | Proceso sin arrancar. Pruebas anteriores no repetidas. |

## 9. Evidencia de funcionamiento

- [Revisión, comparación y límites](../SECURITY_REVIEW.md).
- [Comandos de aplicación del gitlink](../EXTERNAL_INTEGRATIONS.md).

## 10. Riesgos y hallazgos de seguridad

- El nuevo pin retrocede 111 commits de fuente respecto al gitlink actual. Escrutinio adicional de Scrapy y binarios/dependencias de terceros pendiente. Falta verificar controles efectivos de ejecución.

## 11. Decisiones técnicas y justificación

- Adopción condicional como referencia de auditoría: Alinea el repositorio con lo distribuido y con los archivos verificados. La operación Git es independiente del entorno instalado.

## 12. Consumo de tokens por agente y modelo

No registrado en la evidencia disponible.

## 13. Costos medidos

No registrado en la evidencia disponible.

## 14. Duración de la fase

No medida.

## 15. Problemas encontrados y soluciones

- Git del superproyecto de solo lectura: Se compararon commits en un repositorio temporal y se dejó el procedimiento para el mantenedor.

## 16. Componentes pendientes

- Aplicar gitlink y regenerar inventarios en un checkout con todos los submódulos ya disponibles.
- Validar alcance del aviso de Scrapy y controles de autenticación, ACL, aislamiento y red.
- Consumo de esta sesión no medido. Sin subagentes.

## 17. Decisiones que requieren autorización

- Aplicación manual del gitlink en un checkout escribible antes de registrar el pin como activo.

## 18. Commits, Pull Requests y enlaces

**Commits:**
No registrado en la evidencia disponible.

**Pull Requests:**
No registrado en la evidencia disponible.

**Enlaces:**
- [PyPI 0.5.6](https://pypi.org/project/openviking/0.5.6/)
- [Release v0.5.6](https://github.com/volcengine/OpenViking/releases/tag/v0.5.6)
- [Aviso OSV](https://osv.dev/vulnerability/PYSEC-2017-83)

## 19. Recomendación para la siguiente fase

Aplicar el pin como referencia de procedencia. Mantener deshabilitada la ejecución del piloto hasta cerrar los controles pendientes.
