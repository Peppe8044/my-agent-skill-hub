# ADR-0006: Agent Memory como componente reutilizable, local y aislado por proyecto

- Estado: Aceptada (pendiente de verificación MCP por el orquestador)
- Fecha: 2026-11-28
- Contexto: se necesita memoria persistente entre sesiones sin APIs de pago, sin mezclar proyectos y sin tocar la configuración global del usuario. `rohitg00/agentmemory` (submódulo `external/agentmemory`, commit 5c9e2e6) ofrece un servicio REST + servidor MCP; su CLI descarga el motor `iii` a `~/.agentmemory/bin` y guarda el secreto en `~/.agentmemory` salvo que se redirijan.
- Opciones: (A) instancia global única; (B) `--instance N` del propio CLI; (C) una instancia por proyecto con directorio de datos y HOME propios, puerto registrado por proyecto.
- Decisión: C.
  - Datos en `<proyecto>/.agent-hub/memory/{data,home}` (ignorado por git); `config.json` registra host `127.0.0.1` y puerto (3200 + hash(ruta)%100 * 10, saltando puertos ocupados; REST N, visor N+2, motor N+46023).
  - Variables usadas: `AGENTMEMORY_DATA_DIR`, `AGENTMEMORY_ENV_FILE`, `AGENTMEMORY_TOOLS=core`, `AGENTMEMORY_AUTO_COMPRESS=false`, `AGENTMEMORY_INJECT_CONTEXT=false`, `AGENTMEMORY_URL`; `USERPROFILE`/`HOME` redirigidos a `.agent-hub/memory/home` para que el motor `iii` (~6 MB) y el secreto no se instalen en el HOME real. Se eliminan del entorno las claves de proveedores (sin LLM, sin compresión por LLM).
  - Embeddings locales: desactivados. El código fijado los soporta (`EMBEDDING_PROVIDER=local`, `Xenova/all-MiniLM-L6-v2`) pero descargan el modelo en la primera petición y no se midió beneficio; el recall usa BM25.
  - Sin hooks de captura de agentmemory ni importación de conversaciones. Integración solo por MCP: entrada `agentmemory` en `.mcp.json` del proyecto (fusión idempotente, conserva otros servidores) que ejecuta `node external/agentmemory/dist/cli.mjs mcp` con `AGENTMEMORY_URL` y `AGENTMEMORY_DATA_DIR` (el secreto se lee de `data/secret`, nunca se escribe en `.mcp.json`). La entrada contiene rutas absolutas de la máquina.
  - Skills: las de `plugin/skills` documentan el plugin y sus hooks/REST; no se registran (ninguna compatible sin activar los hooks descartados).
  - Servicio: `python scripts/hub.py memory start|stop|status|recover|configure|configure-codex --target <dir>`. La fase 6.2 usa la instancia explícita 1 bajo el directorio de cada proyecto. `stop` delega solo si el estado Compose coincide con los puertos y rutas locales. `recover` espera la parada antes de retirar locks obsoletos. Los registros de ejecución antiguos requieren reconciliación manual.
  - Codex usa una entrada stdio local opcional y el proxy REST de la instancia. `configure-codex` agrega la entrada al TOML del proyecto bajo demanda, y `start` se solicita por separado.
  - Dependencias (una vez, en el checkout fijado; `node_modules`/`dist` fuera de git): `cd external/agentmemory && npm install --ignore-scripts && npm run build`.
- Consecuencias: el primer arranque descarga el motor fijado al directorio del proyecto. El build puede modificar archivos rastreados de `plugin/scripts` del submódulo. Las entradas MCP de memoria se regeneran en cada máquina porque usan rutas absolutas.
- Revisión: las pruebas de seguridad de la fase 6.2 están en `docs/SECURITY_REVIEW.md`. La parada real requiere repetir la prueba con lectura CIM habilitada.
