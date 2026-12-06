# Spec: Remove the OSP console

- Date: 2026-12-01
- Status: satisfied
- traces_to: ADR docs/adr/2026-12-01-remove-console.md
- Tech refs: TRD docs/trd/archive/2026-10-27-role-management-system/architecture.md

## Background

The console is a `tsc`-built read-only SPA for role profiles, work logs, and
the former module graph. The module view is gone (TopoCodology), and roles/work
logs already have CLI and JSON API surfaces. This Spec removes the console and
everything that exists only to build, serve, test, or install it.

## Target state

**Remove:** `console/` (source, build config, dist), the FastAPI static mount,
`console/dist` from installer/runtime/payload asset lists, console tests, and
console sections in current docs.

**Keep:** role packages, all non-console skills, work logs (DB + JSONL), the
commit gate, the evidence gate, OBSERVING/ARMED, the kanban and its done-gate,
the document pipeline, `roleloader`/`osp`, and the JSON API.

## Contract

- `GET /` returns 404; the server is API-only.
- `GET /api/health`, roles, activation, work logs, commit requests, projects,
  and shutdown routes are unchanged.
- `osp install` and the Windows installer copy no console files.
- `node --test tests/*.test.mjs` runs the roleloader suite only.
- `GET /api/worklogs` and `roleloader log/list` stay the work-log interfaces.

## Removal inventory

| Surface | Files | Action | Verification |
|---|---|---|---|
| Console app | `console/build.mjs`, `console/index.html`, `console/package.json`, `console/package-lock.json`, `console/tsconfig.json`, `console/src/**`, `console/dist/**` | delete | `git ls-files console` empty |
| Static serving | `server/app.py` | remove `StaticFiles` import and the `/` mount | `GET /` 404; health 200 |
| Runtime copy | `scripts/osp_install.py` | remove `console/dist` from `RUNTIME_DIRS` | install test has no console dir |
| Installer build | `scripts/build_installer.py` | remove `console/dist` from `ASSET_DIRS` | build-installer test passes |
| Setup payload | `scripts/osp_setup.py` | remove `console/dist` from `PAYLOAD_ASSETS` | setup tests pass |
| Console tests | `tests/console.test.mjs`, `tests/test_console.py` | delete | node/pytest suites pass |
| Install assertions | `tests/test_install.py`, `tests/test_build_installer.py`, `tests/test_osp_setup.py` | remove console assets and marker assertions | suites pass |
| Docs | `README.md`, `docs/README.md`, TRD, PRD, prior Orca ADR | remove console sections; state API/CLI alternatives | reference sweep |

## Ordered steps

1. Add a failing API test: `GET /` is 404 while `/api/health` is 200.
2. Remove the static mount and `StaticFiles` import.
3. Remove `console/dist` from the three asset lists and update fixtures.
4. Delete the console tracked files and console tests.
5. Update README, docs/README, TRD, and PRD; add the ADR.
6. Run `uv run pytest -q`, `node --test tests/*.test.mjs`, and `osp_init`.

## Acceptance criteria

- [x] C1 The working tree has no console source, build, or dist files (`git status --short console` shows only deletions); `console/node_modules` is ignored.
- [x] C2 `GET /` returns 404 and `GET /api/health` returns 200; `server/app.py` has no `StaticFiles` or console mount.
- [x] C3 `RUNTIME_DIRS`, `ASSET_DIRS`, and `PAYLOAD_ASSETS` contain no `console/dist`; installer and setup tests pass.
- [x] C4 `tests/console.test.mjs` and `tests/test_console.py` are deleted; the Node suite runs only roleloader.
- [x] C5 `uv run pytest -q` and `node --test tests/*.test.mjs` pass with recorded output.
- [x] C6 README, docs/README, TRD, and PRD describe an API/CLI-only OSP; historical docs stay unchanged.
- [x] C7 `python scripts/osp_init.py` runs after the structure change.

## Evidence

- `git status --short console` shows 33 tracked console files deleted; the only remaining local entry is ignored `console/node_modules`.
- `tests/test_api_roles.py::test_console_root_is_gone` passes: `GET /` is 404 and `GET /api/health` is 200.
- `uv run pytest -q` → `243 passed, 1 warning in 129.91s`.
- `node --test tests/*.test.mjs` → `36 pass, 0 fail` (roleloader suite only).
- `RUNTIME_DIRS`, `ASSET_DIRS`, and `PAYLOAD_ASSETS` no longer contain `console/dist`; the affected installer/setup/API tests passed (`94 passed` in the focused run).
- `python scripts/osp_init.py` ran after the change: 135 files across 14 directories.
- `git diff --check` passes (only Git line-ending warnings).

## Out of scope

- Version bump, plugin rebuild, and reinstall of the local runtime.
- A replacement UI, Orca panel, or standalone console project.
- Changing the role, work-log, gate, kanban, or document contracts.
- Removing `console/node_modules` locally (ignored build cache; no tracked files).
