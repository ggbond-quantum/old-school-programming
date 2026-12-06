# Spec: Role system milestone M1 — roles, database, API, roleloader

- Date: 2026-10-27
- Status: active
- traces_to: PRD docs/prd/archive/2026-10-27-role-management-system/ (T-large)
- Tech refs: TRD docs/trd/archive/2026-10-27-role-management-system/conventions.md

## Background

M1 turns the four thin stage cards into ten role packages, adds the local SQLite store and FastAPI server, and ships the `roleloader` CLI plus the activation bundle, work-log, commit-gate, and module-ingestion APIs. The console (M2) and workflow dispatch (M3) follow in later milestones.

## Acceptance criteria

- [x] C1 `roles/` holds 10 role packages (`analyst`, `architect`, `builder`, `dev`, `pm`, `ux-designer`, `osp-analyst`, `osp-architect`, `engineer`, `reviewer`), each with `role.toml` + `SKILL.md`; `skills/` holds the 19 ported `osp-*` workflow skills they reference. Evidence: `node scripts/roleloader.mjs sync` reports `10 roles, 0 errors`.
- [x] C2 Server start creates `.osp/roles.db` with `roles`, `role_menu`, `worklogs`, `workflow_runs`, `commit_requests`, `graph_snapshots`, `modules`, `module_edges`, foreign keys on, WAL on; a second init changes nothing. Evidence: `uv run pytest -k schema`.
- [x] C3 `GET http://127.0.0.1:6677/api/health` returns `{"status":"ok"}`; `OSP_ROLE_PORT=6667` serves on 6667. Evidence: terminal output from both ports.
- [x] C4 `GET /api/roles` lists 10; `GET /api/roles/architect` returns the profile + menu; `GET /api/roles/architect/activation` returns profile, `SKILL.md`, latest 5 work logs, latest 5 ADRs, and a project-context excerpt. Evidence: `node scripts/roleloader.mjs load architect --json`.
- [x] C5 A second `sync` reports `0 added, 0 updated`; an invalid package returns an error entry while the other 10 rows remain intact. Evidence: `uv run pytest -k sync`.
- [x] C6 `POST /api/worklogs` writes a DB row and appends `.osp/roles/<id>/worklog.jsonl`; `GET /api/worklogs?role_id=...` returns it after a server restart. Evidence: `uv run pytest -k worklog`.
- [x] C7 Commit gate: create → pending; approve commits exactly the listed files and stores the hash; reject leaves the tree unchanged; a tree changed after the request returns 409; no push is ever run. Evidence: `uv run pytest -k commit` using a temp git repo.
- [x] C8 `POST /api/modules/refresh` stores a real snapshot of this repo (nodes, edges, purposes, communities, isolated flag); `GET /api/modules` returns the latest snapshot; a second refresh replaces it. Evidence: pytest + terminal node/edge counts.
- [x] C9 `node scripts/roleloader.mjs list|sync|load|new|serve|stop|status` all work; `new` writes a valid package and refuses a duplicate id. Evidence: `node --test tests/roleloader.test.mjs`.
- [x] C10 `roleloader serve` starts the server and writes `.osp/role-server.pid`; `roleloader stop` and `POST /api/shutdown` both stop it. Evidence: terminal output.
- [x] C11 `uv run pytest` (at least 12 tests) and `node --test tests/roleloader.test.mjs` are green. Evidence: full output shown in the transcript.
- [x] C12 README and `docs/README.md` document the new commands; ADR, TRD, `.osp/plan.md`, and the kanban row are synced; `python scripts/osp_init.py` runs after the new directories. Evidence: file links + command output.

## Write-back check

After all criteria pass, close the loop before declaring done:

- [x] New architectural decision made? → write an ADR (docs/adr/2026-10-27-role-system-database-and-server.md is already drafted; confirm or amend)
- [x] Conventions or architecture changed? → update the TRD (docs/trd/archive/2026-10-27-role-management-system/)
- [x] Project structure changed? → refresh the digest: `python scripts/osp_init.py`

## Out of scope (moved to M2/M3)

- TypeScript console views and the constellation/module graphs.
- Workflow role dispatch, commit approval loop, and server start/stop orchestration.
- Docker packaging.
