# ADR 0005. Perfiles MCP por sesion

Se acepta para la fase 10.4. El paquete de instalacion mantiene la seleccion de skills y hooks. El manifiesto agrega una seleccion MCP independiente con minimal para proyectos nuevos y manifiestos anteriores.

Se considero eliminar definiciones de los archivos nativos. Eso perderia configuracion historica y aun dejaria integraciones heredadas. Se eligio filtrar al lanzar, reusar configuraciones equivalentes y conservar la configuracion especifica de cada cliente. Codex requiere desactivar servidores por nombre porque fusiona tablas vacias. Las Apps y los plugins se controlan aparte. Claude usa la lista estricta y un ajuste de conectores para la sesion.

El ADR 0004 sigue aplicando a las declaraciones heredadas de GitHub y ClickUp cuando ambos perfiles instalados son full. El perfil se revierte con update o se cambia solo para la sesion con launch. Se mantienen Python y los clientes existentes.
