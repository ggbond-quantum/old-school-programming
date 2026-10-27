# Plan: Role system M1 — roles, database, API, roleloader

- Date: 2026-10-27
- Status: active
- Related: Spec docs/specs/2026-10-27-role-system-m1.md; PRD docs/prd/2026-10-27-role-management-system/; TRD docs/trd/2026-10-27-role-management-system/; ADR docs/adr/2026-10-27-role-system-database-and-server.md

## Goal

Ship the M1 vertical slice: ten role packages, nineteen local workflow skills, the SQLite store, the local FastAPI server, the activation/work-log/commit-gate/module APIs, and the `roleloader` CLI — all proven by tests and runnable on port 6677.

## Scope

- In: `roles/*/role.toml` + `SKILL.md`, `skills/osp-*/SKILL.md` (19 ported skills), `server/`, `console/` skeleton (no views yet), `scripts/roleloader.mjs`, `pyproject.toml`, tests, `.gitignore` runtime entries, `commands/roleloader.md` (+ `.trae` copy), README/docs/README, `.osp/plan.md`, kanban.
- Out: console views (M2), constellation/module rendering (M2), workflow dispatch (M3), Docker (deferred), remote/auth/LLM memory.

## Steps (TDD — red before green, one slice at a time)

1. **Pre-register** the Plan, Spec, ADR, `.osp/plan.md`, and kanban row. Evidence: files exist; `python scripts/osp_board.py list` shows the M1 row in doing.
2. **Slice A — role packages:** write `roles/<id>/role.toml` + `SKILL.md` for 10 roles and port the 19 BMAD skills to `skills/osp-*`; add the TOML validator test first (missing field, duplicate id, unknown capability). Evidence: validator tests green; `roleloader sync` reports `10 roles, 0 errors`.
3. **Slice B — schema:** write the failing schema test (8 tables, FK on, idempotent second init), then `server/db.py`. Evidence: `uv run pytest -k schema` green.
4. **Slice C — server core:** failing health/list/detail test, then `server/app.py` + `server/roles.py` read paths. Evidence: health on 6677; 10 roles returned.
5. **Slice D — activation:** failing bundle test (5 logs, 5 ADRs, context excerpt), then `server/roles.py` activation builder. Evidence: `roleloader load architect --json` shows all sections.
6. **Slice E — work logs:** failing append/list/restart test, then `server/worklogs.py` + JSONL writer. Evidence: pytest green; `.osp/roles/<id>/worklog.jsonl` has one line.
7. **Slice F — commit gate:** failing temp-git tests (approve exact files, reject, stale tree 409, no push), then `server/commits.py`. Evidence: pytest green; a temp repo commit hash is stored.
8. **Slice G — modules:** failing refresh/latest test, then `server/modules.py` + `scripts/__init__.py`. Evidence: snapshot node/edge counts match `osp_graph`; second refresh replaces.
9. **Slice H — CLI:** failing `node:test` for sync/load/new duplicate refusal, then `scripts/roleloader.mjs`. Evidence: `node --test tests/roleloader.test.mjs` green.
10. **Slice I — lifecycle:** `serve`/`stop`/`status` + `POST /api/shutdown`; failing process test first. Evidence: PID file appears, health drops after stop.
11. **Write-back:** README + docs/README + command copies; run `python scripts/osp_init.py`; check every Spec criterion in both Spec and `.osp/plan.md`; move the kanban row to done. Evidence: clean evidence run + links.

## Three essentials per step

Each step reports: (1) what the step does, (2) what the new code does, (3) what a successful run shows. No later-step code is handed out early.

## Risks

- Role package volume (10 roles) invites copy-paste drift → one validator + one sync test enforce the schema.
- Git commit tests can touch the real repo → every test runs against a temporary git repo, never the workspace.
- Port 6677 may be occupied → `serve` fails readably and never kills an unknown process.
- ADR/rollback: DB is rebuildable; deleting `.osp/roles.db` and running `sync` restores the index.

## Revision 2026-10-27b — naming and skill port

The BMAD prefix is retired: the six personas are `analyst`, `architect`, `builder`, `dev`, `pm`, `ux-designer`; the original OSP cards became `osp-analyst` and `osp-architect`. All 19 referenced BMAD skills are rewritten as local `skills/osp-*/SKILL.md` files that map outputs onto OSP documents, the kanban, and TDD; no `_bmad` scripts or external skill names remain.

## Refs

- Spec: docs/specs/2026-10-27-role-system-m1.md
- PRD: docs/prd/2026-10-27-role-management-system/
- TRD: docs/trd/2026-10-27-role-management-system/
