# Reporte de fase 10.4: Optimización MCP

Documento sintético generado de forma determinista. No incluye registros completos.

## 1. Número de fase y objetivo

Fase 10.4: Optimización MCP

Objetivo: Reducir integraciones innecesarias y contexto inicial con perfiles por sesión.

## 2. Resumen ejecutivo

- Seis perfiles heredables con minimal como predeterminado.
- Codex CLI aislado: 3 servidores habilitados antes y 0 en minimal. Claude: 2 declaraciones del instalador anterior frente a 0 en la configuración temporal minimal.
- 168 pruebas aprobadas. Herramientas efectivas, contexto de definiciones y consumo del turno no medidos.

## 3. Estado inicial y estado final

**Estado inicial:**
- PR 11, base 6cebdb3. El instalador full declaraba GitHub y ClickUp en un proyecto limpio. El launcher Claude heredaba las configuraciones nativas. No existía launcher Codex.

**Estado final:**
- Claude Code: cantidad de servidores declarados en configuración simulada por perfil, en orden minimal, development, github, management, gamedev y full: 0, 1, 2, 1, 1, 3. Total real previo y posterior no medido.
- Codex CLI 0.172.0, fixture con GitHub por dos nombres y un servidor ajeno: 3 habilitados antes. Por perfil: 0, 1, 2, 1, 1, 3. Apps y plugins reportaron false con las opciones de sesión.
- Archivos, terminal y Git local se conservan por el cliente. Docs, GitHub y ClickUp se habilitan selectivamente. Godot CLI y pixel art usan terminal y skills locales. Sus binarios no se encontraron en PATH.

## 4. Componentes implementados

- Registro de integraciones, manifiesto, instalador, launchers y pruebas con configuraciones aisladas.

## 5. Archivos creados y modificados

Creados:
No registrado en la evidencia disponible.

Modificados:
- scripts/mcp_profiles.py, scripts/bootstrap.py, scripts/project_install.py, scripts/hub.py, scripts/integrations.py
- registry/integrations.json, tests/test_mcp_profiles.py, documentación y ADR 0005

## 6. Versiones y dependencias

- Codex CLI 0.172.0. Claude Code no ejecutado.

## 7. Comandos relevantes ejecutados

- `python scripts/hub.py validate`: Pasó. Hashes externos y hooks ECC omitidos por submódulos sin inicializar.
- `python scripts/hub.py report check`: Pasó.
- `python scripts/hub.py check-docs --base origin/main`: Pasó sobre el historial actual del PR. Los registros nuevos están en el diff de trabajo.
- `git -c core.safecrlf=false diff --check 6cebdb3`: Pasó.

## 8. Resultados reales de pruebas

| Prueba | Estado | Evidencia |
|---|---|---|
| python -m unittest discover -s tests -q | ✅ pasó | 168 pruebas. Incluye rutas de instalación, actualización, perfiles y aislamiento. |

## 9. Evidencia de funcionamiento

- Codex: mcp list --json y features list con CODEX_HOME temporal. GitHub se conservó una vez y minimal excluyó todos los servidores del fixture.
- Claude: subprocess simulado verificó lista estricta, conectores desactivados por entorno, contenido temporal y configuración de proyecto preservada.
- No hubo definiciones vivas de herramientas en estas comprobaciones. Cantidad de herramientas, tokens de sus definiciones y ahorro calculado no medidos.

## 10. Riesgos y hallazgos de seguridad

- Las políticas administradas y herramientas nativas dependen del cliente. Los Apps del host de escritorio no se verificaron. Cada MCP puede requerir autenticación separada.

## 11. Decisiones técnicas y justificación

- Aplicar perfiles al lanzar: Preserva personalizaciones y permite una selección por sesión sin cambios globales.

## 12. Consumo de tokens por agente y modelo

No registrado en la evidencia disponible.

## 13. Costos medidos

No registrado en la evidencia disponible.

## 14. Duración de la fase

No registrado en la evidencia disponible.

## 15. Problemas encontrados y soluciones

- Cadena mcp_servers={} conservaba entradas heredadas de Codex: Desactivación por servidor con comprobación posterior de inventario.

## 16. Componentes pendientes

- Consumo principal frente al objetivo de 5000 tokens sin caché más salida: no medido. Ejecutores: ninguno.
- Sesión real, disponibilidad efectiva de herramientas, handshake y estimación de definiciones pendientes.

## 17. Decisiones que requieren autorización

- Trabajo local sobre PR 11. Se respetaron los límites de Claude, servicios, dependencias, configuraciones globales y publicación.

## 18. Commits, Pull Requests y enlaces

**Commits:**
- Base 6cebdb3

**Pull Requests:**
- PR 11

**Enlaces:**
No registrado en la evidencia disponible.

## 19. Recomendación para la siguiente fase

Fase 10.4 lista para revisión local.
