
## Fase 11.1

La entrada simulada valida el UUID, rutas y limites. La salida valida el turno
terminal y referencias de evidencia. Los procesos inyectados son funciones
de prueba. No se accedio a credenciales. Hallazgo bloqueante de arquitectura:
un filtro textual de Bash/PowerShell no garantiza que todo arranque de Codex
pase por admision. Ver ADR 0008. La mitigacion de esta entrega es omitir el
arranque de procesos y la integracion activa.
