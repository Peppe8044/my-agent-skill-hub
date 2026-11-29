# Protocolo del piloto local de OpenViking 0.5.6

**Estado: preparado, pendiente de ejecución.** Usar un entorno desechable sin enlaces a proyectos de trabajo, con el runtime y modelos ya disponibles y sin interfaz de red externa, por ejemplo una VM ya aprovisionada con el adaptador desconectado y sin carpetas compartidas. Ejecutar OpenViking y Ollama dentro del mismo perímetro. Si no existe ese entorno, detener la prueba. No cambiar reglas del firewall global.

1. Usar una identidad sin privilegios, almacenamiento nuevo y ACL explícitas para esa identidad, SYSTEM y administradores autorizados. Comprobar ancestros, junctions, archivos temporales y logs. Preparar dos espacios desechables con credenciales distintas. Negar a ambos acceso al resto de los datos.
2. Preparar una copia de configuración local y pasarla explícitamente al proceso. Fijar `server.host=127.0.0.1`, `server.auth_mode=api_key` y una clave raíz aleatoria fuera del repositorio con ACL protegida. Usar la clave raíz solo para provisionar y una clave de usuario para consultas. Configurar Ollama en loopback, almacenamiento local, OTEL deshabilitado y `LITELLM_LOCAL_MODEL_COST_MAP=True` en el hijo. No heredar proxies ni variables de proveedores, exportadores o callbacks. Limitar la ingesta a cinco Markdown sintéticos de hasta 64 KiB por archivo, sin enlaces, HTML, imágenes ni rutas embebidas.
3. Verificar interfaces, listeners y conexiones atribuidas a ambos procesos al arranque y durante la prueba. Solo se permiten loopback y los puertos locales previstos. Una solicitud sin clave o con clave incorrecta debe recibir 401 o 403 en una ruta protegida. La clave de A debe acceder solo a su propio marcador sintético, la de B al suyo. Validar que la selección de archivos rechaza entradas fuera de la raíz autorizada antes de la carga. Parar ante escucha externa, tráfico externo, fuga entre espacios o permisos inesperados. Cerrar mediante el handle del proceso de prueba y comprobar que se liberó el puerto.

## A/B de cinco consultas

Antes de ejecutar, crear cinco archivos individuales con un encabezado y el dato indicado. Añadir distractores sintéticos que no contradigan esos datos y congelar el corpus. Cada pregunta usa exactamente el mismo modelo, instrucciones, límites de salida y rúbrica en ambas ramas.

| Archivo | Consulta | Hechos requeridos |
| --- | --- | --- |
| cola.md | ¿Cuánto trabajo concurrente admite la cola de Orión? | 3 tareas activas |
| retencion.md | ¿Cuánto tiempo conserva Delta los informes? | 14 días |
| acceso.md | ¿Quién puede aprobar el alta de Lira? | El rol Supervisor |
| respaldo.md | ¿Cuándo se hace la copia y cómo se verifica? | Viernes a las 18:00 y SHA-256 |
| rutas.md | ¿Qué destinos usa Nadir para ingesta y consulta? | Ingesta en /entrada y consulta en /consulta |

- A entrega los cinco archivos completos. B entrega los resultados selectivos de OpenViking, deduplicados y citados, comenzando por L0 y ampliando a L1/L2 dentro del límite. Alternar A/B por pregunta tras un calentamiento idéntico. Conservar orden y fuentes entregadas por ejecución.
- Registrar documentos, bytes UTF-8 y tokens estimados con el mismo método en ambas ramas. Si se usa bytes/4, etiquetarlo como aproximación. Registrar exactitud como hechos correctos sobre hechos emitidos y cobertura como hechos requeridos presentes sobre hechos esperados. Una respuesta vacía tiene cobertura cero. Registrar latencia de recuperación y total, CPU/RAM y GPU/VRAM. Calcular `100 × (1 − total B / total A)` con totales de contexto estimado.
- Aceptar si pasan las pruebas de aislamiento, B mantiene todos los hechos requeridos, no agrega errores y reduce el contexto estimado al menos 50 %. Las cifras de tokens estimados se reportan separadas del uso real de los clientes. El protocolo no mide cuota de Claude o Codex.
