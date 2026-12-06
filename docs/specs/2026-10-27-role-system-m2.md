# Spec: Role system milestone M2 — TypeScript console

- Date: 2026-10-27
- Status: active
- traces_to: PRD docs/prd/archive/2026-10-27-role-management-system/ (F8, F9, F10)
- Tech refs: TRD docs/trd/archive/2026-10-27-role-management-system/

## Background

M1 delivered the JSON API on `127.0.0.1:6677` (the original 6666 is blocked by Chromium as an IRC unsafe port). M2 adds the read-only console: role profiles, work-log list, the constellation view, and the module graph. The console is TypeScript compiled by `tsc` into plain ES modules; it uses the DOM and Canvas 2D with no framework and no bundler, and FastAPI serves `console/dist`.

## Acceptance criteria

- [x] C1 `cd console && npm run build` compiles the TypeScript sources into `console/dist` (strict mode, ES modules, plain DOM/Canvas); the build copies `index.html` and `styles.css`, and `dist/main.js` is the entry module.
- [x] C2 `GET /` serves the built console and its assets; a temporary-dist test proves the static mount without depending on the real build.
- [x] C3 The roles view lists all 10 packages; selecting one shows persona fields, principles, activation, menu, recent work logs, and ADRs from the activation bundle.
- [x] C4 The work-log view shows a newest-first table with a role filter and text search, and an explicit empty state.
- [x] C5 The constellation view renders log nodes plus role hubs with role/file/date links, a deterministic seeded layout, degree brightness, pan/zoom, hover details, and click-to-focus.
- [x] C6 The module view renders the latest snapshot with community hulls, purpose labels, directed reference edges, an isolated-module list, search, hover details, and a refresh action; it shows an empty state when no snapshot exists.
- [x] C7 No framework, bundler, or runtime dependency; every request is same-origin `/api`; failures surface as a readable banner, never a blank page.
- [x] C8 Evidence: `npm run build` succeeds; pytest and node tests are green; a browser smoke pass on `127.0.0.1:6677` with seeded logs exercises all four views, with screenshots saved under `.screenshots/` (gitignored).
- [x] C9 README + TRD + `.osp/plan.md` + kanban synced; `python scripts/osp_init.py` run after the new directory.

## Write-back check

- [x] Architecture or conventions changed? → update the TRD (static mount, console module map, build command).
- [x] README documents the console build/run path.
- [x] Project structure changed? → `python scripts/osp_init.py`; kanban row to done.

## Out of scope

- Workflow role dispatch and commit approval orchestration (M3).
- Docker packaging.
- Editing roles or work logs from the console (read-only; refresh modules is the only write action).
