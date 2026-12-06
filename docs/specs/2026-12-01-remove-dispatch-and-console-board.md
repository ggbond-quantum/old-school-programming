# Spec: Remove OSP dispatch and console board; add a work-session key

- Date: 2026-12-01
- Status: satisfied
- traces_to: ADR docs/adr/2026-12-01-osp-scope-after-orca.md
- Tech refs: TRD docs/trd/archive/2026-10-27-role-management-system/conventions.md

## Background

The ADR makes OSP a governance layer: Orca owns execution, while OSP owns roles, work logs, documents, gates, explanations, and architecture evaluation. This Spec removes the execution surface that duplicates Orca — the M3 dispatcher, the parallel plan, and the console/server kanban — while keeping the file-based kanban and its Spec-bound done-gate. It also adds a `session` label so work logs and commit requests stay groupable without a run lifecycle.

## Target state

**Keep:** role packages and `sync`/`load`/`new`/`rename-role`; the activation bundle (`load --prompt`) as the Orca bot blueprint; work logs (DB + JSONL); the commit gate; hooks, OBSERVING/ARMED, reason codes, and `osp-why`; `osp-graph`/`osp-eval`; console Roles/Logs/Modules; `.osp/kanban.md`, `scripts/osp_board.py`, the done-gate, and `osp board*`.

**Remove:** the OSP-owned dispatcher (`osp-workflow` steps 6–10, `roleloader run-start|run-close`, `server/runs.py`, `/api/runs*`, `workflow_runs.roles`/`server_started` use), the parallel plan, the server board (`server/board.py`, `/api/board*`), and the console Board tab. `workflow_runs` and the `run_id` columns are frozen historical data; no new row is written. Phase 2 may drop them.

## Contract

- **Session:** free-form text, conventionally the active Spec path (`docs/specs/<file>.md`) or `task:<slug>` for T-small. It is stored on work logs and commit requests, mirrored into `worklog.jsonl`, returned by the API, and accepted by `GET /api/worklogs?session=...` / `GET /api/commits/requests?session=...`. Empty is allowed for ad-hoc logs.
- **Work log:** `osp log --role <id> --summary "..." [--session "..."] [--files a,b] [--commit <hash>]`; repo form `node scripts/roleloader.mjs log ...`.
- **Commit request:** `osp request --role <id> --task "..." --message "..." --files a,b [--session "..."] [--evidence "..."]`; the gate and approval are unchanged.
- **Board:** `osp board|board-add|board-move` stay and operate on the file, not the server. `roleloader board*` also stays and shells out to `python scripts/osp_board.py` with `TRAE_PROJECT_DIR=<project root>`.

## Removal inventory

| Surface | Files | Action | Tests |
|---|---|---|---|
| Run API | `server/runs.py`, `server/app.py` | delete the module; remove the `runs` import, `RunInput`, `RunCloseInput`, and `/api/runs*` routes | delete `tests/test_runs.py`; rewrite `tests/test_orchestration.py` as a gate/work-log flow |
| Run CLI | `scripts/roleloader.mjs`, `cli/osp.py` | remove `startRun`/`closeRun`, their cases, usage lines, and `DELEGATED` entries | `tests/roleloader.test.mjs` remove run cases and retarget `/api/runs?limit=2`; `tests/test_osp_cli.py` remove run delegation |
| Run role arrays | `server/roles.py` | remove `_runs_containing`, the `workflow_runs.roles` update, and the `runs` count | `tests/test_role_rename.py` remove run seed/assertions |
| Board API | `server/board.py`, `server/app.py` | delete the module; remove the `board` import, `BoardTaskInput`, `BoardMoveInput`, and `/api/board*` routes | split `tests/test_board.py`: keep direct `osp_board` tests, delete server API tests; remove the board block from `tests/test_projects.py` |
| Board CLI | `scripts/roleloader.mjs` | replace `/api/board` calls with `execFileSync(pythonPath(), [scripts/osp_board.py, ...])` and `TRAE_PROJECT_DIR=<root>` | `tests/roleloader.test.mjs` board cases use a temp project |
| Console Board | `console/index.html`, `console/src/main.ts`, `console/src/api.ts`, `console/src/types.ts`, `console/src/views/board.ts`, `console/src/styles.css` | remove the tab, view/import/hash, API methods, types, and CSS | `tests/console.test.mjs` remove board cases |
| Session | `server/db.py`, `server/worklogs.py`, `server/commits.py`, `server/app.py`, `scripts/roleloader.mjs` | add `session` columns (idempotent ALTER), inputs, outputs, filters, and CLI flags; keep `run_id` read-only | `tests/test_db.py`, `tests/test_worklogs.py`, `tests/test_commit_requests_api.py` |
| Workflow skill | `skills/osp-workflow/SKILL.md` | rewrite steps 6–10: session label, role export, gate, work log; no dispatch/run | manual review; grep |
| Roleloader skill | `skills/roleloader/SKILL.md` | remove run; board is local; `request`/`log --session` | manual review; grep |
| Reference sweep | `skills/osp-help`, `osp-party-mode`, `osp-status`, `osp-board` | remove dispatch/run/server-board references | grep |
| Docs | `README.md`, `docs/README.md`, PRD F11/F13, TRD architecture/conventions | update the target state; historical specs/plans untouched | grep |

## Ordered steps (TDD)

1. Add failing tests for the target state: `/api/runs` and `/api/board*` 404, no run/board server dependency, local board output, console tabs, `session` round-trip, rename without runs.
2. Remove the server surfaces (`runs.py`, `board.py`, imports, models, routes).
3. Rewire `roleloader board*` to the file, remove run verbs, and update `cli/osp.py`.
4. Remove the console Board tab/view/API/types/CSS; rebuild.
5. Add `session` columns, inputs, filters, the JSONL field, and CLI flags.
6. Rewrite the `osp-workflow` and `roleloader` skills; sweep references.
7. Update README/docs/PRD/TRD; run the full suites and record evidence.

## Acceptance criteria

- [x] C1 `GET|POST /api/runs` and `/api/board*` return 404; `server/runs.py` and `server/board.py` are deleted.
- [x] C2 `roleloader run-start|run-close` are unknown commands; `roleloader board*` works in a temp project with no server; `osp board*` keeps its exit codes.
- [x] C3 Console has only Roles / Work logs / Modules; no Board tab/view/types/CSS; `cd console && npm run build` passes.
- [x] C4 `worklogs` and `commit_requests` store/return `session`; the JSONL record includes it; `?session=` filters work; `run_id` remains readable for history.
- [x] C5 `osp-workflow` contains no `run-start`/`run-close`, no "one sub-agent per role", and no sequential dispatch; it uses `--session` and host execution.
- [x] C6 `rename-role` no longer reads/writes `workflow_runs`; `updated` excludes `runs`; the rename tests pass.
- [x] C7 Gate behavior is unchanged: `tests/test_commits.py`, `tests/test_commit_requests_api.py`, and the hook tests pass.
- [x] C8 `uv run pytest -q` and `node --test tests/*.test.mjs` pass; the console build passes; the exact output is recorded.
- [x] C9 README, `docs/README.md`, PRD F11/F13, and TRD architecture/conventions reflect the target; historical specs/plans are not edited.
- [x] C10 Board row K30 is done through the gate; `.osp/plan.md` mirrors every criterion; `python scripts/osp_init.py` is run after the structure changes.

## Out of scope

- Dropping `workflow_runs`/`run_id` (Phase 2 migration).
- Role×module fit, Orca adapter code, worktree-per-role, and parallel execution.
- Console changes beyond removing Board; role menus remain documentation.

## Write-back check

- [x] ADR already recorded (2026-12-01); update TRD architecture/conventions.
- [x] README/docs/PRD updated; no historical spec edits.
- [x] `python scripts/osp_init.py` after the structure changes.
- [x] Board K30 done only after all criteria pass.
