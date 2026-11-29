# External integration candidates

Audit exact commit, source, license, permissions, dependencies and hooks before installation. Installation follows the tiered model below: rule-based approval, a small active tier of skills detected natively by Claude Code, and an on-demand catalog (`.agent-hub/catalog/`) reached through `skill-catalog`. Upstream code is never executed; hooks, MCP servers, plugins and services (Agent Memory, OpenViking) are never activated. See docs/decisions/0005-external-capabilities.md.

- rohitg00/agentmemory: isolated memory pilot.
- K-Dense-AI/scientific-agent-skills: selective statistics.
- mukul975/Anthropic-Cybersecurity-Skills: defensive subset.
- volcengine/OpenViking: isolated later evaluation. AGPL-3.0 allows redistribution under copyleft conditions; keeping it out of installed projects is a project policy, not a licence prohibition.
- harness-engineer/awesome-harness-engineering: reference.
- cathrynlavery/diagram-design: selective diagram skill.
- affaan-m/ECC: selective hooks and skills after conflict audit.
- morluto/rea: authorized isolated lab.

Local skills are original starter procedures, not imported upstream implementations.

## Tiered installation model
- Approval is rule-based: license allow-list, canonical copies only, own skills win duplicates, code files never imported, code-dependent skills need human review, defensive security only, unsafe patterns rejected, external agents only `sonnet` or `haiku`.
- Active tier: a few approved skills installed in the project's `.claude/skills/` and `.agents/skills/`, detected natively by Claude Code.
- Catalog tier: the rest in `.agent-hub/catalog/`, searched with `.agent-hub/bin/catalog.py` (`search`, `show`, `enable`, `disable`) through the `skill-catalog` skill; one catalog skill is loaded at a time.
- Provenance (repository, pinned commit, sha256, license) is recorded in the manifest. Backups go to `.agent-hub/backups/`; `python scripts/hub.py rollback --target PATH` restores them.
- Inventory and reports are regenerated with `python scripts/hub.py external-scan`.

## Upstream checkout
All eight are pinned submodules in `external/`. Run `git submodule update --init` from the hub root to fetch their source. Do not execute upstream installers, hooks or scripts before review. The hub's own model policy remains authoritative (Opus only for the orchestrator; no upstream hook, agent or installer is activated, and the only installed hook is the hub's `model_guard`). Upstream licenses remain separate; verify before redistribution.

- `external/agentmemory`: `5c9e2e698bda138dcb7de50ee4dd3260ee4fb8eb`
- `external/scientific-agent-skills`: `c21d13b3cc2894680229ba9959a53281acb9200e`
- `external/Anthropic-Cybersecurity-Skills`: `54a798831d2266a3ca61ce68a7acb80b81160d57`
- `external/OpenViking`: `600babf130a8dcb1b2ec811e8211c582ca0ae83b`
- `external/awesome-harness-engineering`: `0b14b85ab0fe286ee19dbe3ad36d7ce5b3fc5c55`
- `external/diagram-design`: `795eec47fd376e5dda0b9e056a49520060cd2f13`
- `external/ECC`: `4adeee6732a12d1540f49a4d50a38ce8c97f9a53`
- `external/rea`: `8ff311b4ca0c67bfe45d811aecb6a68483a649af`

### OpenViking 0.5.6 — procedencia del runtime y procedimiento histórico

La fase 9.5 mantiene el gitlink original. La procedencia del runtime se registra por separado en `registry/integrations.json`. El procedimiento de la fase 9.4 se conserva como referencia histórica y queda fuera del alcance del piloto.

El registro de integración recoge el candidato. El Git del superproyecto en este sandbox es de solo lectura. Ejecutar desde un checkout escribible con los demás submódulos ya inicializados. Los regeneradores inventarían solo los submódulos presentes y podrían retirar entradas ajenas si faltan. Detenerse ante cualquier código distinto de cero y preservar cambios locales existentes.

```powershell
git -c http.sslBackend=openssl submodule update --init -- external/OpenViking
git -C external/OpenViking status --short
# Continuar únicamente si el estado del submódulo está limpio.
git -C external/OpenViking -c http.sslBackend=openssl fetch --no-tags origin tag v0.5.6
git -C external/OpenViking switch --detach 831ad81f5838d3502812a48bbec2e1d2930ed13c
git add -- external/OpenViking
python scripts/hub.py external-scan
python scripts/hub.py hooks registry
git diff --cached --submodule=short -- external/OpenViking
git diff --stat
python scripts/external_scan.py --check
python scripts/hub.py hooks registry --check
python scripts/hub.py validate
```

Tras verificar el gitlink, actualizar su línea en esta página y marcar el candidato como aplicado en `registry/integrations.json`. Revisar los inventarios antes de registrar sus cambios. Para revertir solo el pin antes de confirmar, volver con `git -C external/OpenViking switch --detach 600babf130a8dcb1b2ec811e8211c582ca0ae83b`, ejecutar `git add -- external/OpenViking` y regenerar los inventarios desde ese estado.

### Cierre temporal de OpenViking

OpenViking permanece experimental y deshabilitado por defecto. El laboratorio y el gitlink original se conservan. La fase 9.4 registró la procedencia del runtime por separado. La fase 9.6 dejó el piloto bloqueado por falta de perímetro aislado acreditado y por la inicialización de MCP en el arranque estándar. La autorización sigue pendiente de verificar esos controles, autenticación, ACL, aislamiento entre cuentas y tráfico. El A/B sigue sin mediciones. [Última evidencia de fase 9](reports/PHASE_09_6_REPORT.md).

Para preparar el PR documental local, usar el checkout actual de fase 9, que está en `feat/openviking-integration`. Estos comandos son para el mantenedor con Git escribible. Verificar el diff antes de confirmar. Excluir `phase10-isolated/` y `ov-phase94.git/` del PR.

```powershell
git branch --show-current
git diff --cached --name-only
git add -- .gitignore PROJECT_BRIEF.md TASK_PLAN.md docs/CHANGELOG.md docs/EXTERNAL_INTEGRATIONS.md docs/SECURITY_REVIEW.md docs/WORK_LOG.md registry/integrations.json docs/reports/LATEST_REPORT.md docs/reports/OPENVIKING_PILOT.md docs/reports/OPENVIKING_PILOT_PREFLIGHT.md
foreach ($n in 3..6) {
    git add -- "docs/reports/PHASE_09_${n}_REPORT.md" "docs/reports/data/PHASE_09_${n}.json"
    if ($LASTEXITCODE) { throw 'Falló la preparación de fase 9.' }
}
git diff --cached --check
git diff --cached --stat
```

Crear la rama de fase 10 desde la revisión base, en un worktree distinto. Copiar exclusivamente los archivos de fase 10 indicados en su reporte, incluido su propio `LATEST_REPORT.md` y su entrada de bitácora. Validar que el diff de la nueva rama contiene solo fase 10.

```powershell
git worktree add -b feat/token-optimization ../agent-hub-phase10 dc0b5a6
```
