# Fase 10.3 — Control de presupuesto

Colaboradores del hub y proyectos instalados. PR 11, base 93a9c01. Controlar la admisión de ejecutores mediante uso observado, reservas persistentes y límites de fase, sesión y perfil. Registrar alertas, checkpoint y consumo por rol.

Conservar límites históricos y controles de seguridad. El objetivo de 5.000 tokens de entrada sin caché más salida se registra solo con evidencia. Riesgos principales: carreras entre hooks, eventos faltantes y consumo posterior a la admisión. Sin Claude, subagentes, dependencias, servicios, publicación, fusión ni fase 10.4.

## Fase 10.4

Usuarios del hub requieren perfiles por sesión, predeterminado minimal, herencia de instalación y preservación de configuración personalizada. Aceptación mediante inventario estático de ambos clientes, prueba aislada de Codex CLI y gates del repositorio. Sin subagentes, sesiones interactivas, servicios, cambios globales ni publicación.

## Fase 10.5.0

El mantenedor debe poder ejecutar un piloto aislado sobre PR 11. Se acepta con ambos brazos reproducibles, perfil minimal comprobado y rúbrica de cinco casos. Meta experimental del 50 % de entrada no cacheada más salida. Sin sesiones durante la preparación ni servicios externos.

## Fase 10.5.3

El mantenedor ejecuta un solo par A/B desde un entorno desechable con datos sinteticos y autenticacion ChatGPT existente. Aceptacion mediante sesiones efimeras, mismo modelo low, evidencia de escritura y TCP en cada exec, rubrica clamp y comparacion JSON y Markdown. La lectura externa observada obliga a proteger el almacen de autenticacion y a excluir datos personales y laborales del entorno de las herramientas.


## Fase 10.6. Herencia permanente

Validar para mantenedores del Hub la herencia en proyectos sinteticos via install, new, bootstrap y update. Aceptacion por inventario, integridad, politica, perfiles, preservacion, idempotencia y continuidad. Alcance local, sin inferencia ni servicios nuevos.

## Fase 11.1

Opus coordina y Codex ejecuta revisiones de solo lectura. El mantenedor necesita un
contrato verificable con alcance, aceptacion, presupuesto, timeout y evidencia.
La aceptacion exige admision compartida y ausencia de rutas alternativas desde el
shell. La fase usa procesos simulados y excluye inferencia y cambios globales.

## Fase 11.2

Opus solicita revisiones de solo lectura y el operador del Hub administra el
ledger. Se acepta admision cooperativa compartida, UUID persistentes,
presupuestos por proveedor y recuperacion explicita. Verificar en procesos
sinteticos, con el lanzador real cerrado hasta revision de seguridad. El
alcance excluye mediacion obligatoria del SO, inferencia e infraestructura.

## Fase 11.3.1

El mantenedor y el revisor independiente necesitan evidencia para decidir sobre
el lanzador cooperativo. La entrega exige pruebas sinteticas de contencion,
limites y recuperacion, y un informe de controles efectivos y pendientes.
Compuerta real cerrada. Sin inferencia ni cambios de infraestructura.


## Fase 12.1

El mantenedor prepara el Hub candidato para el equipo de Dungeon Architect
sobre PR 11 (f6d528f). Un proyecto Godot nuevo debe recibir Pixel Art y
heredar los controles del Hub con MCP minimal. Codex independiente conserva
workspace-write, approval never y red de herramientas deshabilitada.
La evidencia sera una instalacion limpia, operaciones CLI sobre el demo y
los gates del Hub. La compuerta real de delegacion permanece cerrada.
El alcance se limita a las diferencias de los PR indicados y su adaptacion
local. Sin inferencia, instalaciones de dependencias ni publicacion.

## Fase 12.4

Usuarios: equipos Godot, web, API, ciencia de datos y SRE. Criterio: altas core/minimal sin red, opciones explicitas y actualizaciones conservadoras. Alcance: CLI y configuracion local. Riesgo: ampliar permisos o borrar componentes si el manifiesto es ambiguo. Evidencia: proyectos sinteticos y suite completa.

## Fase 12.5.1

Candidato estable restringido para mantenedores y operadores supervisados.
Incluye core/minimal, agentes y skills propios, Godot y pixel art local.
Aceptación mediante pruebas sintéticas de policy, procedencia, lanzamiento sin
escrituras de instalación, inventario MCP y recuperación. Los límites son
sin clientes reales, servicios, credenciales, dependencias ni integración
externa. Los riesgos principales son configuraciones locales engañosas,
instalaciones incompletas y precedencia de configuración del runtime.
