# ADR 0007: configuración nativa de Codex por proyecto

**Estado:** implementada en fase 6.

El hub necesita que Codex funcione en el repositorio central y en los destinos. Se eligió versionar un TOML mínimo y tramitarlo con el manifiesto, las copias de respaldo y la reconciliación del instalador. Mantener la configuración en el perfil global habría dependido del equipo de cada usuario. Traducir automáticamente agentes, hooks y MCP de Claude habría añadido permisos y dependencias difíciles de verificar.

El valor predeterminado de solo lectura permite inspeccionar repositorios. Una ejecución de edición requiere elegir explícitamente `workspace-write`. El límite nativo acota el paralelismo y la profundidad. La disponibilidad de skills sigue el proceso de instalación existente y la cuota se observa con el runtime. Los proyectos que ya personalizaron su TOML revisan la propuesta antes de incorporarla.

Para retirar la integración de un proyecto, revierte el commit que introdujo el TOML o recupera la configuración previa desde el respaldo del instalador si está disponible. Conserva cualquier edición local posterior.
