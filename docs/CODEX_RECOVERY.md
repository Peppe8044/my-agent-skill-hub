# Recuperación de inicio de Codex y reconciliación del Hub

En el repositorio original y el worktree anterior, Codex falló al iniciar con `account/read failed: failed to load workspace requirements: invalid data (code -32603)`. La causa raíz permanece sin confirmar.

El mantenedor verificó el arranque en cuatro entornos, en este orden.

1. Directorio temporal limpio.
2. Directorio con el TOML del Hub.
3. Directorio con Git y `AGENTS.md`.
4. Clon limpio completo de PR #7 en `c469c9a`.

El cuarto entorno funciona con `workspace-write`, `network_access=true` y `approval_policy=never`. GitHub por `codex_apps` y Context7 funcionan, ClickUp está autenticado y GitHub MCP independiente permanece deshabilitado por diseño. La evidencia muestra una recuperación del servicio. La configuración original, su estado local y las diferencias entre sesiones siguen sin aislarse como posibles factores.

## Recuperar el acceso

1. Abrir una sesión de Codex desde el clon limpio validado. Comprobar HEAD con `git rev-parse HEAD` y el estado con `git status --short --branch`. Para recrear la línea base, clonar en una ruta nueva y seleccionar el SHA completo `c469c9aff0d1b96ace5bd5cdd79b2ccd7fc82739` si sigue disponible. Mantener el perfil de permisos probado y usar el lanzador predeterminado sin el opt-in de GitHub independiente.
2. Confirmar que la sesión carga el workspace. Si reaparece el error, registrar código, fecha, versión, tipo de directorio y estado de inicio. Repetir la progresión de los cuatro entornos solo para aislar una diferencia nueva. Mantener local cualquier diagnóstico que pueda incluir datos de cuentas o configuración sensible.
3. Continuar desde el clon validado. El original y el worktree anterior quedan como respaldo de la investigación.

## Reconciliar en un clon paralelo

Procedimiento para el mantenedor, pendiente de ejecución. Usar almacenamiento privado fuera de ambos clones y el SHA de destino aprobado. Hasta cerrar la revisión, usar el SHA validado únicamente para preparar la reconciliación local.

1. Hacer inventario local del original por rutas, usando `git status --short --branch --untracked-files=all`, `git status --short --ignored`, `git worktree list --porcelain` y `git ls-files --stage external/agentmemory`. Registrar la rama, HEAD, referencias locales relevantes y la ruta Git común si es un worktree. Inventariar también el submódulo de Agent Memory si está presente, incluidos cambios propios y artefactos ignorados. Mantener los resultados privados.
2. Guardar una copia privada verificada del árbol local, incluidos archivos ignorados autorizados, parches, runtime compilado, y directorio Git común si es necesario para recuperar commits o stash. Mantener archivos sensibles y estado de memoria en su ubicación protegida o en un respaldo privado autorizado. Exportar por separado las diferencias staged y unstaged con `git diff --cached --binary --output=<ruta-privada>` y `git diff --binary --output=<ruta-privada>`. Usar un bundle Git privado para commits y referencias que solo existan localmente y comprobarlo con `git bundle verify`. Los parches, el bundle y la copia cumplen funciones distintas para la restauración.
3. Crear un clon nuevo y una rama local de reconciliación sobre el SHA de destino. Importar commits locales seleccionados desde el bundle y revisar conflictos. Comprobar el parche staged con `git apply --check --index` y aplicarlo con `git apply --index` si procede. Después comprobar y aplicar el parche unstaged sin `--index`. Resolver solapamientos en esa rama antes de copiar archivos locales. Copiar por lista explícita, detectando colisiones y revisando por separado ajustes de Codex y metadatos del workspace.
4. Si se requiere Agent Memory, inicializar únicamente `external/agentmemory` en el clon nuevo y verificar su HEAD contra el gitlink. Reaplicar allí sus parches verificados. Conservar el runtime compilado en el respaldo y reutilizarlo solo si coinciden SHA, parches de origen, plataforma y dependencias necesarias. Verificar que los artefactos copiados coinciden con el respaldo mediante hashes locales. Tratar los PID, locks, rutas absolutas y metadata Compose anterior como datos de recuperación. Preparar estado de runtime nuevo antes de un futuro arranque autorizado.
5. Verificar rama, HEAD, estado del índice, archivos locales restaurados y parches del submódulo. Probar el inicio de Codex con el mismo perfil, manteniendo Agent Memory y OpenViking detenidos durante la reconciliación. Revisar el árbol pendiente antes de cualquier commit o push. Conservar el original y el respaldo hasta validar el reemplazo. Ante un conflicto o fallo de inicio, regresar al clon limpio validado y retomar en una rama local nueva.
