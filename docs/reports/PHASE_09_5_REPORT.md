# Reporte de fase 09.5: Validación final de seguridad de OpenViking

Documento sintético generado de forma determinista. No incluye registros completos.

## 1. Número de fase y objetivo

Fase 9.5: Validación final de seguridad de OpenViking

Objetivo: Decidir sobre un piloto aislado con OpenViking 0.5.6 y corpus Markdown sintético.

## 2. Resumen ejecutivo

- CONDICIONAL. La ruta Markdown acotada queda fuera de la exposición del aviso de Scrapy. La configuración actual requiere endurecimiento antes del arranque.

## 3. Estado inicial y estado final

**Estado inicial:**
- Pin original y procedencia del runtime verificada en fase 9.4.

**Estado final:**
- Pin original mantenido. Procedencia del runtime registrada por separado. Laboratorio detenido.

## 4. Componentes implementados

- Revisión estática de configuración, ACL, rutas Markdown y cambios de seguridad prioritarios.
- Protocolo de aislamiento y A/B preparado.

## 5. Archivos creados y modificados

Creados:
- docs/reports/OPENVIKING_PILOT.md
- docs/reports/data/PHASE_09_5.json
- docs/reports/PHASE_09_5_REPORT.md

Modificados:
- .gitignore
- registry/integrations.json
- docs/EXTERNAL_INTEGRATIONS.md
- docs/SECURITY_REVIEW.md
- docs/WORK_LOG.md
- docs/reports/LATEST_REPORT.md

## 6. Versiones y dependencias

- OpenViking 0.5.6 y LiteLLM 1.103.10 según 9.4. Scrapy 2.20.0.

## 7. Comandos relevantes ejecutados

- `git ls-files -s external/OpenViking`: gitlink original 600babf130a8dcb1b2ec811e8211c582ca0ae83b
- `git log / diff filtrados 831ad81..600babf`: revisión focalizada de auth, ingesta, privacidad y telemetría
- `Python json y PowerShell Get-Acl`: configuración leída sin credenciales, ACL heredadas con entradas adicionales
- `python scripts/hub.py validate / report check`: PASS estructural y chequeo del informe correcto, verificaciones externas omitidas por falta de submódulos

## 8. Resultados reales de pruebas

| Prueba | Estado | Evidencia |
|---|---|---|
| Revisión estática de exposición Scrapy | ✅ pasó | El flujo definido excluye crawling, URLs y descarga HTTP de archivos. |
| Configuración del laboratorio para aislamiento | ❌ falló | Modo dev con el archivo actual, ACL insuficientemente verificadas y sin contención de salida acreditada. |
| Aislamiento y A/B sintético | ⏳ pendiente | Protocolo preparado. Sin ejecución ni métricas. |

## 9. Evidencia de funcionamiento

- [Revisión de seguridad](../SECURITY_REVIEW.md).
- [Protocolo del piloto](OPENVIKING_PILOT.md).

## 10. Riesgos y hallazgos de seguridad

- Modo dev, permisos heredados y salida de red no verificada impiden utilizar el laboratorio tal como está configurado.

## 11. Decisiones técnicas y justificación

- Piloto condicionado con pin original: Se separa el gitlink de la referencia verificable del runtime. Solo se contempla un ensayo aislado y con entradas sintéticas.

## 12. Consumo de tokens por agente y modelo

No registrado en la evidencia disponible.

## 13. Costos medidos

No registrado en la evidencia disponible.

## 14. Duración de la fase

No medida.

## 15. Problemas encontrados y soluciones

- El primer diff parcial intentó obtener blobs con Schannel y falló: Se usó OpenSSL por comando para la comparación focalizada.

## 16. Componentes pendientes

- Entorno aislado, verificación de controles en ejecución y A/B.
- Consumo del orquestador sin medir. Sin subagentes.

## 17. Decisiones que requieren autorización

- Autorizar la ejecución cuando el perímetro, ACL y configuración cumplan el protocolo.

## 18. Commits, Pull Requests y enlaces

**Commits:**
No registrado en la evidencia disponible.

**Pull Requests:**
No registrado en la evidencia disponible.

**Enlaces:**
- [Aviso OSV](https://osv.dev/vulnerability/PYSEC-2017-83)

## 19. Recomendación para la siguiente fase

Ejecutar únicamente el protocolo acotado tras verificar las precondiciones.
