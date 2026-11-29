# Reporte de fase 09.3: OpenViking local y eficiencia de contexto

Documento sintético generado de forma determinista. No incluye registros completos.

## 1. Número de fase y objetivo

Fase 9.3: OpenViking local y eficiencia de contexto

Objetivo: Evaluar OpenViking como capacidad opt-in del Hub y medir si la recuperación documental reduce el contexto al menos 50 % con cobertura completa.

## 2. Resumen ejecutivo

- Se registró la validación previa del mantenedor y se inspeccionaron metadatos y controles estáticos.
- La publicación de PyPI está asociada a un commit distinto del pin. Integración y A/B detenidos según el criterio de la fase.

## 3. Estado inicial y estado final

**Estado inicial:**
- Laboratorio existente en %LOCALAPPDATA%/AgentHub/labs/openviking/.venv, con configuración ov.conf en el directorio del laboratorio.

**Estado final:**
- Laboratorio intacto. El Hub conserva su comportamiento y el reporte registra las condiciones de reanudación.

## 4. Componentes implementados

- Revisión de procedencia, dependencias, licencia y controles de ejecución.
- Plan de integración y protocolo A/B pendientes de ejecución.

## 5. Archivos creados y modificados

Creados:
- PROJECT_BRIEF.md
- TASK_PLAN.md
- docs/SECURITY_REVIEW.md
- docs/reports/data/PHASE_09_3.json
- docs/reports/PHASE_09_3_REPORT.md

Modificados:
- docs/WORK_LOG.md
- docs/CHANGELOG.md
- docs/reports/LATEST_REPORT.md

## 6. Versiones y dependencias

- Windows 11, Python 3.13.15, uv y RTX 3060 de 12 GB, según el mantenedor. Python 3.13.15 también confirmado en la sesión.
- METADATA local: OpenViking 0.5.6, SDK 0.1.21 y LiteLLM 1.103.10. Se contaron 326 distribuciones.

## 7. Comandos relevantes ejecutados

- `python --version`: Python 3.13.15
- `git ls-remote https://github.com/volcengine/OpenViking.git refs/tags/v0.5.6 refs/tags/v0.5.6^{}`: falló por Schannel SEC_E_NO_CREDENTIALS. Se consultó la atestación pública por navegador.
- `python scripts/hub.py report render --data docs/reports/data/PHASE_09_3.json`: genera el informe
- `python scripts/hub.py report latest`: actualiza el puntero de traspaso
- `python scripts/hub.py report check`: correcto
- `python scripts/hub.py validate`: PASS. Verificaciones de submódulos externos y entradas ECC omitidas por falta de inicialización.

## 8. Resultados reales de pruebas

| Prueba | Estado | Evidencia |
|---|---|---|
| Compatibilidad de dependencias | ✅ pasó | Mantenedor, uv pip check, 326 dependencias. No repetido. |
| Doctor, health y persistencia | ✅ pasó | Mantenedor, precarga de BGE-M3, servidor 127.0.0.1:1933, persistencia tras reinicio y puerto liberado. No repetido. |
| Recuperación sintética | ✅ pasó | Mantenedor, tres documentos, Top-1 3/3, búsquedas de 3.36 s, 0.143 s y 0.055 s. SDK HTTP devuelve diccionarios. OPENVIKING_RETRIEVAL_OK y TEST_EXIT_CODE=0. No repetido. |
| Equivalencia con el pin | ⏳ pendiente | Commit de publicación distinto. Equivalencia de código y artefacto instalado sin acreditar. |
| A/B documental y consumo local | ⏳ pendiente | Sin ejecución. Tokens estimados, documentos, exactitud, cobertura, latencia, consumo local y reducción porcentual sin medir. |

## 9. Evidencia de funcionamiento

- Mantenedor: Ollama en http://127.0.0.1:11434, BGE-M3 con 1024 dimensiones y 100 % GPU, Qwen3.5:4b hasta 63.55 tokens/s de salida.
- [PyPI 0.5.6](https://pypi.org/project/openviking/0.5.6/) consigna el commit de publicación 831ad81f5838d3502812a48bbec2e1d2930ed13c para el sdist y el wheel Windows x64.

## 10. Riesgos y hallazgos de seguridad

- [Revisión de seguridad](../SECURITY_REVIEW.md). Procedencia, avisos transitivos, autenticación efectiva, ACL, aislamiento y tráfico local aún por verificar.

## 11. Decisiones técnicas y justificación

- Detener la ejecución del piloto: La procedencia requerida no se acreditó. Se conservó la evidencia disponible sin repetir las pruebas previas.

## 12. Consumo de tokens por agente y modelo

No registrado en la evidencia disponible.

## 13. Costos medidos

No registrado en la evidencia disponible.

## 14. Duración de la fase

No medida.

## 15. Problemas encontrados y soluciones

- Pin externo 600babf130a8dcb1b2ec811e8211c582ca0ae83b distinto del commit de publicación: Se documentó la diferencia y se dejó pendiente conciliar el pin y verificar el artefacto instalado.

## 16. Componentes pendientes

- Comandos opt-in, ciclo de vida seguro, precarga, almacenamiento por proyecto, indexación incremental y recuperación L0/L1/L2.
- A/B, con la misma lista de documentos públicos del Hub, cinco consultas y rúbrica de hechos esperados. Medir exactitud de afirmaciones, cobertura de hechos requeridos, fuentes únicas, latencia y CPU/RAM/GPU/VRAM local. Estimar tokens con el mismo método en A y B. Calcular 100 × (1 − tokens B / tokens A) y exigir al menos 50 % sin pérdida de hechos requeridos.
- Consumo del orquestador y costo de esta sesión sin medir. Sin ejecutores ni Claude. Cuota real de Claude/Codex pendiente de una medición posterior en clientes.

## 17. Decisiones que requieren autorización

- El mantenedor debe confirmar qué artefacto y revisión se fijarán tras resolver la diferencia de procedencia.

## 18. Commits, Pull Requests y enlaces

**Commits:**
No registrado en la evidencia disponible.

**Pull Requests:**
No registrado en la evidencia disponible.

**Enlaces:**
- [Commit fijado](https://github.com/volcengine/OpenViking/commit/600babf130a8dcb1b2ec811e8211c582ca0ae83b)
- [Release 0.5.6](https://github.com/volcengine/OpenViking/releases/tag/v0.5.6)

## 19. Recomendación para la siguiente fase

Conciliar procedencia y validar controles antes de ejecutar el piloto. Si se revierte esta entrega, retirar los cambios documentales de la fase y regenerar el puntero con report latest.
