# Fase 7 · Evaluación de Godot MCP

**Estado: bloqueada por seguridad.** Base de la rama `feat/godot-mcp-integration` verificada contra `origin/main` en `dc0b5a613514d25216770b0a23432198157a1336`.

## Alcance y criterios de aceptación

Los futuros proyectos Godot del Hub deben poder activar un único servidor MCP por proyecto, con configuración local compatible con Claude y Codex. La aceptación requiere una versión fijada y auditada, herencia por `install`, `bootstrap` y `update`, diagnóstico mediante `doctor` y una prueba real de escena, nodo y GDScript en Windows. La revisión evita modificar instalaciones de Steam, configuraciones globales y repositorios de terceros. Los PR de Agent Memory y Codex CLI quedan fuera de la fase.

## Comparación de fuentes

Fecha del último commit de cada revisión consultada. La compatibilidad indicada proviene de las fuentes de cada proyecto.

| Candidato y revisión | Actividad, licencia y requisitos | Decisión |
| --- | --- | --- |
| [OREBRON/godot-mcp](https://github.com/OREBRON/godot-mcp/tree/20ca9bd083ad752d81fdcd7913cf217712512597) | 2026-11-08. Godot 4.4+, pruebas declaradas con 4.7.2 y compilación Go para Windows. La fuente documenta un puente local autenticado. | El árbol revisado carece de una licencia identificable y la [página de releases](https://github.com/OREBRON/godot-mcp/releases) no lista publicaciones. Se requiere verificar derechos antes de distribuir o integrar. |
| [Sods2/godot-mcp](https://github.com/Sods2/godot-mcp/tree/204d1cd2c392bcff1ca767fd6910055b24fc6788) | 2026-10-25. MIT. Node.js, npm, SDK MCP, instalador PowerShell y detección Steam. Documentación de Godot 4.7 y plugin opcional para edición en vivo. | Descartado en esta revisión. El lockfile contiene dependencias con avisos altos y críticos. El servidor intenta conectar de oficio a un puerto local fijo y el puente de edición carece de autenticación. |
| [Fulviuus/godot-mcp](https://github.com/Fulviuus/godot-mcp/tree/8f9760caca300680bfffe564faf98c17b38a8e59) | 2026-07-11. MIT, con atribuciones en NOTICE. Node.js 18+, npm y Godot 4.7 como objetivo. Modo stdio y operaciones headless con un Godot existente mediante `GODOT_BIN`. | Candidato prioritario para reevaluación por su capacidad headless y la opción de desactivar el conjunto avanzado. Su lockfile bloquea la adopción actual. La compatibilidad del MCP con Steam en Windows queda sin prueba de ejecución. |
| [fernforestgames/mcp-server-godot-editor](https://github.com/fernforestgames/mcp-server-godot-editor/tree/d00c4a277d8fd5ef3d35d945e5993b57c681b3a9) | 2026-01-12. MIT. Plugin GDScript para Godot 4.5 que usa el editor y EngineDebugger por stdio, sin runtime Node o Go. Windows queda sin validar. | Su catálogo permite jugar escenas, enviar entradas e inspeccionar el árbol en ejecución. Carece de operaciones para crear o editar escenas, nodos o scripts. |

## Hallazgos de seguridad

Se utilizaron copias temporales y `npm ci --ignore-scripts --no-audit --no-fund`. Las revisiones auditadas son las indicadas en la tabla. Ambas auditorías salieron con código 1.

- **Sods2:** `npm audit --omit=dev --audit-level=high` informó 9 paquetes afectados, con 5 moderados, 3 altos y 1 crítico.
- **Fulviuus:** `npm audit --audit-level=high` informó 9 paquetes afectados, con 3 moderados, 5 altos y 1 crítico. La corrección propuesta para Zod requiere una actualización mayor.
- Ambos lockfiles incluyen el SDK MCP afectado por avisos altos y `proxy-addr` afectado por un aviso crítico. El aviso crítico corresponde a una dependencia asociada con HTTP. La auditoría no demuestra que ese aviso sea explotable por stdio. El conjunto de dependencias fijado y el alcance efectivo de los modos de ejecución requieren revisión antes de aprobar la integración. [Aviso de proxy-addr](https://github.com/advisories/GHSA-jqcg-44mw-7w3h) · [Aviso del SDK MCP](https://github.com/advisories/GHSA-f897-62hf-6gxq)

## Evidencia en Windows

El binario de Steam indicado devolvió `4.7.2.stable.steam.ed1daf0bf` con `--headless --version`. Un proyecto temporal con `Node2D`, un hijo `Marker2D` y un GDScript conectado al nodo raíz se ejecutó con `--headless --path <proyecto-temporal> --quit-after 120`. El script verificó el tipo del hijo y emitió `PHASE7_HEADLESS_OK`. Código de salida 0. Godot informó que no pudo leer el almacén de certificados de Windows durante esa ejecución.

Los dos proyectos TypeScript compilaron durante la evaluación. La compilación solo valida el paso de build. La inicialización MCP, la enumeración de herramientas y las llamadas de edición quedaron pendientes. Context7 no estaba expuesto a la sesión. Para context-budget se consultó la entrada de catálogo de ECC. El consumo de la sesión principal no se midió y no se lanzaron ejecutores.

## Plan de reanudación

1. Reevaluar una revisión de Fulviuus con dependencias corregidas y fijar el commit y su lockfile solo después de repetir la auditoría y revisar el alcance de las herramientas habilitadas.
2. Probar en un proyecto temporal con el Godot de Steam. Verificar el handshake MCP por stdio, la creación o edición de la escena, el nodo y el GDScript, y el resultado headless sobre los archivos intervenidos por MCP.
3. Registrar el servidor aprobado como capacidad opt-in, generar la configuración local para ambos clientes sin entradas duplicadas e integrar la herencia con los flujos existentes. Verificar que un proyecto ajeno a Godot y uno sin opt-in quedan sin Godot MCP, y que las entradas preexistentes se preservan.
4. Añadir el diagnóstico, instrucciones de instalación y recuperación, y abrir el PR funcional independiente hacia `main` después de verificarlo.

El cambio actual se revierte restaurando los archivos de documentación de esta evaluación. No hay configuración de servidor que desactivar.
