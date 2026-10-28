# Plan: Role system M5 — machine runtime, multi-project, installer

- Date: 2026-10-28
- Status: completed
- Related: Spec docs/specs/2026-10-28-role-system-m5.md; PRD docs/prd/2026-10-27-role-management-system/ (F14); TRD docs/trd/2026-10-27-role-management-system/; ADR docs/adr/2026-10-27-role-system-database-and-server.md; ADR docs/adr/2026-10-23-kanban-board.md; design proposal `.trae/documents/osp-distribution-and-runtime-install.md` (gitignored, decision record only)

## Goal

Make the plugin installable by other people: one machine-level runtime (custom directory) serving many projects from a single server instance, installed by a stdlib Python installer. Trae stays the only host; the runtime is host-agnostic; Docker is designed but not implemented.

## Decisions (user-confirmed)

- Runtime: machine-level, `--runtime-dir` overridable (default `%LOCALAPPDATA%\osp` / `~/.local/share/osp`).
- Topology: one server instance, many projects via a registry; per-project SQLite.
- Installer: `python scripts/osp_install.py` (stdlib only).
- Hosts: Trae only now; `--host` and `install.json.host` leave the adapter seam.
- Docker: future optional runtime; feasibility documented, not built.

## Architecture

- Runtime dir: `server/`, `console/dist/`, default `roles/`, `templates/`, `scripts/`, `.venv/`, `runtime.json` (version, port, python), `projects.json` (registry).
- Project dir: `.trae/` plugin, thin `scripts/` (hook + roleloader), seeded `roles/`, `.osp/config.json` (`project_id`, `runtime_dir`), `.osp/roles.db`, `.osp/roles/*.jsonl`, `.osp/kanban.md`, `docs/`.
- Project id = directory-name slug, `-2`/`-3` on collision (no hashing).
- API: `GET|POST|DELETE /api/projects`; every business route accepts `?project=<id>`; missing project resolves to `OSP_PROJECT` → sole project → 400 `PROJECT_REQUIRED`.
- Dev mode: `create_app(root=...)` with no registry keeps the current single-root behavior, so this repo and its tests run unchanged.

## Scope

- In: `server/config.py`, `server/projects.py`, `server/app.py`, `scripts/roleloader.mjs`, `scripts/osp_install.py`, console project switcher + dist, `tests/test_projects.py`, `tests/test_install.py`, existing test updates, ADR/TRD/PRD/README/commands.
- Out: other agent adapters, Docker implementation, remote/multi-user access, role editing in the console.

## Steps (small, runnable, verified)

1. **Docs-first (architect):** new ADR, TRD architecture/conventions, PRD F14, roadmap M5, README, `docs/README.md`, `commands/roleloader.md` (+ local `.trae` copy). Evidence: diffstat, greps for `?project`, `runtime.json`, `projects.json`.
2. **Runtime config + registry (dev):** `server/config.py` and `server/projects.py` with atomic `projects.json` writes, id dedupe, per-project connections; `tests/test_projects.py`. Evidence: pytest green.
3. **Server + CLI (dev):** registry mode in `app.py`, `/api/projects`, `?project` resolver, legacy `create_app` signature; roleloader `--project`, config/runtime resolution, `serve`/`status`; node tests. Evidence: full pytest + `node --test` green.
4. **Installer (engineer):** `scripts/osp_install.py` with `--target/--runtime-dir/--port/--python/--host/--no-venv/--no-hooks/--force/--dry-run/--upgrade/--uninstall-project/--json`; runtime copy, venv, `.trae` copy, hooks merge + backup, roles seed, `.osp/config.json`, `.gitignore` marker block, registry write, manifest. `tests/test_install.py` e2e in temp dirs. Evidence: pytest green + installer output.
5. **Console switcher (engineer):** `projects()` + central `?project` in `api.ts`, topbar select in `index.html`/`main.ts`, persisted in `localStorage`; dist rebuilt; console test. Evidence: `npm run build`, `node --test`.
6. **Write-back (reviewer):** check every criterion in the Spec and `.osp/plan.md`, `python scripts/osp_init.py`, kanban row to `done`, stop the workflow-started server.

## Completion criteria

- [x] M5 C1 machine runtime installed once (custom dir), two projects share one server instance and port
- [x] M5 C2 project isolation (roles, logs, board, runs); deleting a project DB and `sync` rebuilds it
- [x] M5 C3 dev mode zero-config still works; all existing tests green
- [x] M5 C4 installer e2e on two temp projects incl. hooks merge/backup; health reads both projects
- [x] M5 C5 console project switcher; four views and board follow the selected project
- [x] M5 C6 ADR/TRD/PRD F14/roadmap M5/README/commands synced; Spec checked
- [x] M5 C7 Docker feasibility and M6 plan documented (not implemented)

## Evidence

- Tests: `uv run pytest -q` 75 passed; `node --test` 25 passed; `python evals/run_evals.py` 13 passed / 0 failed; `cd console && npm run build` succeeded.
- Installer e2e (temp runtime, `--no-venv --python .venv\Scripts\python.exe`): two projects `alpha` + `beta` in one registry, one `runtime.json` at port 6681, 47 manifest files each, hooks merged with `hooks.json.bak-*`, dry-run wrote nothing.
- Live machine server on 6681: `/api/projects` → alpha,beta; `/api/roles?project=` → 10 each; alpha board K1 "alpha only", beta board empty; `/api/health` → `mode=machine, projects=2`.
- Installed CLI in `alpha`: `status` → runtime dir, port 6681, projects 2; `board` → K1 only.
- Console browser smoke 6/6: selector alpha/beta, board isolation, roles render for both, no console errors.
- Dev mode on 6677 with the new code: `mode=legacy`, projects 1 (`default`), 10 roles, board K1–K7 with K7 `doing`.
- Commits: architect `969dc4e`, dev `bfc4920`, engineer `c419d6c`; work logs 5–7.

## Risks

- Multi-project connections leak → one connection per project, closed in lifespan; single-threaded uvicorn.
- Port drift → `runtime.json` is the only port authority; projects never store a port.
- Hooks merge conflicts → back up existing `hooks.json`, dedupe by `osp_hook.py`, `--force` to overwrite.
- Upgrade overwrites local edits → manifest-based copy refuses modified files without `--force`.
- Windows paths → absolute paths in configs; argument arrays, no string concatenation.
- Existing API/tests break → legacy `create_app` mode is the regression guard.

## Refs

- Spec: docs/specs/2026-10-28-role-system-m5.md
- Design proposal: `.trae/documents/osp-distribution-and-runtime-install.md`
