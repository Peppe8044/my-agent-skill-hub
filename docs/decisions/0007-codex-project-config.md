# ADR 0007: configuración nativa de Codex por proyecto

**Estado:** implementada en fase 6.

El hub necesita que Codex funcione en el repositorio central y en los destinos. Se eligió versionar un TOML mínimo y tramitarlo con el manifiesto, las copias de respaldo y la reconciliación del instalador. Mantener la configuración en el perfil global habría dependido del equipo de cada usuario. Traducir automáticamente agentes, hooks y MCP de Claude habría añadido permisos y dependencias difíciles de verificar.

En fase 6.1 el owner autorizó `workspace-write`, red para ese sandbox y `approval_policy = "never"` como valores predeterminados de proyecto. El instalador toma los valores de `templates/codex/config.toml`, separado del TOML del hub. Un archivo gestionado sin cambios locales se actualiza y un proyecto con TOML personalizado recibe una propuesta para revisión. El límite nativo acota el paralelismo y la profundidad. La disponibilidad de skills sigue el proceso de instalación existente y la cuota se observa con el runtime.

Para retirar la integración de un proyecto, revierte el commit que introdujo el TOML o recupera la configuración previa desde el respaldo del instalador si está disponible. Conserva cualquier edición local posterior.
# Adenda de fase 6.3

La sesión de Codex usa `codex_apps` como vía preferente para GitHub. El instalador conserva el transporte HTTP independiente deshabilitado. En Windows el lanzador lo habilita de forma explícita y carga el PAT DPAPI del usuario solo para esa sesión. `doctor` verifica la presencia del archivo en el modo optativo. La frontera de confianza abarca el proyecto, el usuario de Windows y el ejecutable de Codex. La configuración MCP de Claude queda fuera de este flujo.
