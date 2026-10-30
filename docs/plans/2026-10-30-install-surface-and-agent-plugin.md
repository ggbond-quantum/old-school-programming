<!--
Template: Plan | Word budget: aim <= 400 words. T-small tasks skip this file (use .osp/plan.md).
Naming: docs/plans/<yyyy-mm-dd>-<title>.md (lowercase ASCII hyphenated slug).
-->

# Plan: install surface and agent plugin

- Date: 2026-10-30
- Status: done
- Related: [Spec](../specs/2026-10-30-install-surface-and-agent-plugin.md), [ADR](../adr/2026-10-30-install-surface-and-agent-plugin.md)

## Goal

`osp install` leaves only hooks plus config in a project, wires `osp hook` from the
machine runtime, and installs the Trae agent plugin at user level (0.1.3) — so a
wired project is clean, hooks cannot silently die on a cwd change, and skills no
longer live twice.

## Scope

- In: hook dispatch inside the runtime (`osp hook`), project install surface
  (hooks + `.osp` config + gitignore block only), post-deploy hook verification,
  legacy-managed file cleanup, user-level agent plugin install with `--agent trae`,
  version 0.1.3 unified, role indexing fallback to runtime roles, tests, docs.
- Out: hosts other than Trae (only the `--agent` seam is reserved), the Windows
  installer GUI, remote plugin marketplaces, multi-agent parallel execution.

## Steps

1. Move hook dispatch into `server/hooks.py`; `scripts/osp_hook.py` becomes a thin
   shim; add `osp hook`. Evidence: pytest hook tests and a manual payload print.
2. Slim `osp_install.install`: drop project plugin copies, scripts, and roles seed;
   write `osp hook`; add `--agent`/`--agent-home`/`--no-agent-plugin`; install the
   user-level plugin 0.1.3; clean legacy managed files on reinstall. Evidence:
   installer tests assert the exact project tree and plugin registry.
3. Add post-deploy hook verification (real command, temp cwd, SessionStart payload)
   with a loud failure when `osp` is not resolvable. Evidence: passing and failing
   tests.
4. Server role sync falls back to runtime `roles/`; project `roles/` still wins.
   Evidence: pytest covering both shapes.
5. Version unification and regression: `uv run pytest -q`, `node --test`,
   `python scripts/build_installer.py --no-exe` payload check.
6. Write-back: ADR, docs/README.md install contract, `python scripts/osp_init.py`,
   kanban done.

## Completion criteria

- [x] C1–C8 of the Spec pass with their evidence.
- [x] `uv run pytest -q` and `node --test` are green.
- [x] The staged payload ships skills, rules, cli, and plugin assets.

## Risks

- `osp` not yet on PATH for a running Trae process → post-deploy verification fails
  loudly with restart guidance; never a silent pass.
- Existing projects carry roles/ and scripts/ → cleanup is limited to files listed
  in the old `.osp/install.json`; `roles/` stays as user data.
- Role fallback could hide built-ins once a project adds `roles/` → project roles
  override per id, runtime roles remain the baseline.
- Version drift between pyproject, server, plugin → one 0.1.3 across all surfaces.

## Refs

- Spec: docs/specs/2026-10-30-install-surface-and-agent-plugin.md
- ADR: docs/adr/2026-10-30-install-surface-and-agent-plugin.md
