# Architecture — osp

> **Status: historical (2026-12-01).** The server/console/CLI/runtime described
> here were removed. See ADR
> [2026-12-01-remove-runtime-cli](../../adr/2026-12-01-remove-runtime-cli.md).

## Tech choices

- **Python 3.12 stdlib for scripts** — `scripts/osp_package.py`, `scripts/osp_install.py`, `scripts/osp_hook.py`, `scripts/osp_init.py`, `scripts/osp_board.py`, `scripts/osp_graph.py`, `scripts/osp_eval.py`, `scripts/osp_bootstrap.py` import only `json`, `pathlib`, `sqlite3`, `tomllib`, `subprocess`, etc. Third-party packages exist only for the server/console toolchain (`pyproject.toml`).
- **Node built-in modules for `scripts/roleloader.mjs`** — role bundles, server lifecycle, and commit requests use `node:fs` / `node:child_process`; tests use `node:test`.
- **FastAPI + `sqlite3` server** — `server/app.py` exposes roles, projects, board, runs, worklogs, commits, and modules; `server/db.py` owns the schema in `.osp/roles.db`.
- **TypeScript console** — `console/src/` compiled by `console/build.mjs` into `console/dist/`.
- **Agent Skills markdown** — `skills/<name>/SKILL.md` (31 directories) is the only prompt surface; hosts read frontmatter `name` + `description`.

## Module map

- Canonical sources: `rules/osp-core.md`, `skills/`, `roles/<id>/`, `templates/`, `scripts/`, `server/`, `console/`, `cli/`, `tests/`, `evals/`.
- `.trae/` — deployment for this project (rules, hooks.json, skills, roles, templates, scripts); gitignored.
- `plugin/` — build output of `scripts/osp_package.py`: `.trae-plugin/plugin.json`, `.claude-plugin/plugin.json`, `assets/osp.svg`, `AGENTS.md`, `README.md`, `hooks/trae-hooks.json`, plus the payload dirs; gitignored.
- Installed plugin registry — the plugin copy at `~/.trae-cn/plugins/local/old-school-programming/1.0.0`; project state lives in `<project>/roles/` and `<project>/.osp/` (`roles.db`, `kanban.md`, `plan.md`, `config.json`).
- Machine runtime — `<runtime-dir>` holds `server/`, `console/dist`, `roles/`, `templates/`, `scripts/`, `.venv/`, `runtime.json`, and `projects.json` (created by `scripts/osp_install.py`).

## Key flows

1. **Package build → install**: `python scripts/osp_package.py --install` deletes `plugin/`, copies `PAYLOAD_DIRS = skills, roles, templates, rules, scripts`, copies `.trae/hooks.json`, writes the two manifests and entry docs, then copies the tree to the local registry and writes `.success`. Observed: 31 skills, 84 files.
2. **Project wiring**: `python scripts/osp_install.py --target <project>` copies `PLUGIN_DIRS = rules, skills, templates` plus `PROJECT_SCRIPTS = osp_hook.py, roleloader.mjs`, installs the runtime dirs (`server`, `console/dist`, `roles`, `templates`, `scripts`), and appends the managed `.gitignore` block.
3. **Host loads skills**: the host reads the manifest's `"skills": "./skills/"`, enumerates `skills/*/SKILL.md`, and exposes one skill per directory name; both manifests carry the same payload, so the host is an adapter only.
4. **Workflow run → commit gate**: `node scripts/roleloader.mjs request --role <id> ...` records a commit request through the server; the board row moves with `python scripts/osp_board.py move <id> done`, which refuses unless the Spec has every criterion checked.
5. **Capability routing**: `scripts/osp_capabilities.py` scans project/user/builtin/plugin skill files, installed plugins, MCP metadata and config, and PATH CLIs, then writes `.osp/capabilities.md` (12-domain handoff table, source counts, missing domains, scan scope, honest boundary). `scripts/osp_init.py` runs the same scan during project initialization. The `osp-workflow` routing step reads the table, records required/optional native capabilities in `.osp/plan.md`, blocks on a missing required capability, and passes both lists plus the preflight instruction into each dispatch prompt. Each role's `## Preflight (required)` checks the required capabilities before work and returns `BLOCKED: missing <capability>` or `ROUTING_GAP`; domain work is delegated to the named native skill/plugin/MCP and the result is recorded as evidence. The scan is filesystem/config only (no network) and degrades to a partial table instead of crashing.
6. **Packaged runtime install/reinstall**: `scripts/osp_setup.py` backs up the complete existing installation into a same-parent `.osp-install-*` workspace before managed mutation, removes only managed payload assets inside the existing root, and copies the new payload there without creating a virtual environment. It never renames the install root. After copying, it runs `uv venv --clear` with the bundled Python against the real install root, installs the new vendored packages, and refreshes managed Node/uv fallbacks and runtime metadata. Failure restores the complete previous tree from the backup; success or successful recovery removes the workspace. The project registry and non-managed user data survive, and the existing custom port is retained unless explicitly replaced. Installer-driven project wiring reuses this environment (`venv=False`).

```mermaid
graph LR
  SRC[canonical skills/ roles/ templates/ rules/ scripts/] --> PKG[plugin/ generated]
  PKG --> REG[~/.trae-cn/plugins/local/old-school-programming/1.0.0]
  REG --> HOST[Trae / Claude Code / Codex]
  SRC --> WIRE[osp_install.py project wiring]
  WIRE --> PROJ[<project>/.trae + <project>/.osp]
  SRC --> CAP[osp_capabilities.py scan]
  CAP --> TABLE[.osp/capabilities.md generated, gitignored]
  TABLE --> ROUTE[osp-workflow routing step]
  ROUTE --> PRE[role Preflight / ROUTING_GAP]
  PRE --> NATIVE[native skill / plugin / MCP handoff]
```

## Boundaries

- Host adapters stop at the two manifests and `AGENTS.md`; no Claude Code/Codex runtime adapter exists.
- No marketplace publishing, signing, or remote registry; `screenshots` stays empty.
- `plugin/` is never committed or hand-edited; local `.trae/` wiring is not the distributable.
- `.osp/capabilities.md` is a generated, gitignored, machine-specific snapshot (filesystem and config only, no network); session caches may make plugin/MCP availability stale, so the table never claims a server is guaranteed.
