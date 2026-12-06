# Spec: Role system milestone M5 — machine runtime, multi-project, installer

- Date: 2026-10-28
- Status: satisfied
- traces_to: PRD docs/prd/archive/2026-10-27-role-management-system/ (F14)
- Tech refs: TRD docs/trd/archive/2026-10-27-role-management-system/

## Background

M1–M4 built a localhost server, console, workflow dispatch, and a board, but everything assumes one project root and the current working directory, and the repo must be cloned to run. M5 makes the plugin installable: one machine-level runtime (custom directory) holds the code and Python environment; one server instance manages many projects; a stdlib Python installer wires a target project (plugin, hooks, roles seed, config, registry). Trae is the only host; the installer keeps a `--host` seam for future agents. Docker is analyzed, not built.

## Acceptance criteria

- [x] C1 A machine runtime installs once at a custom `--runtime-dir`; `runtime.json` stores version, port, python; two projects share one server instance and one port.
- [x] C2 Project isolation: roles, work logs, board, and runs read/write only the selected project's root; each project has `.osp/roles.db`; deleting it and running `roleloader sync` rebuilds the index.
- [x] C3 Dev mode is unchanged: a repo without `.osp/config.json` runs from `cwd` through the legacy `create_app(root=...)` path, and every existing pytest / node test stays green.
- [x] C4 `python scripts/osp_install.py` installs two temporary projects end-to-end (`--no-venv --python <repo venv>`): runtime copy, `.trae` copy, hooks merge with backup, roles seed, `.osp/config.json`, registry write, and a health read that lists both projects.
- [x] C5 The console has a project selector; Roles, Work logs, Modules, and Board follow the selected project, and the choice persists in `localStorage`. `cd console && npm run build` stays green.
- [x] C6 New ADR, TRD architecture/conventions, PRD F14, roadmap M5, README, `docs/README.md`, and `commands/roleloader.md` (plus the local `.trae` copy) are synced; `python scripts/osp_init.py` runs; the Spec and `.osp/plan.md` are checked.
- [x] C7 The Docker feasibility verdict and M6 plan are documented in the ADR/README (no Dockerfile in this milestone).

## Write-back check

- [x] Architecture changed? → ADR 2026-10-28-machine-runtime-multi-project + TRD updates.
- [x] Conventions changed? → TRD conventions (config keys, no hashing, absolute paths).
- [x] Commands changed? → `commands/roleloader.md` + `.trae` copy.
- [x] Project structure changed? → `python scripts/osp_init.py`; kanban row to `done`.

## Out of scope

- Actual adapters for codex / claude / Hermes / deepseek harness / kimi code / pi (`--host` seam only).
- Dockerfile / compose implementation (M6 spike).
- Remote access, multi-user auth, role editing in the console.
- Migrating board storage into SQLite (markdown stays canonical).
