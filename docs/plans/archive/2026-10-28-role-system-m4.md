# Plan: Role system M4 — kanban in the local server

- Date: 2026-10-28
- Status: completed
- Related: Spec docs/specs/2026-10-28-role-system-m4.md; PRD docs/prd/2026-10-27-role-management-system/; TRD docs/trd/2026-10-27-role-management-system/; ADR docs/adr/2026-10-23-kanban-board.md

## Goal

Put the cross-session kanban behind the local role server — HTTP endpoints, `roleloader` verbs, and a console Board tab — while `.osp/kanban.md` stays the committed source of truth and keeps its done-gate.

## Scope

- In: `server/board.py`, board routes in `server/app.py`, `roleloader` board verbs, console `Board` view (+ types/API/styles/index.html/main.ts), `tests/test_board.py`, node test additions, TRD/README/docs/README/command updates.
- Out: moving the board into SQLite; drag-and-drop; auto-committing board mutations; `/osp-workflow` rewiring (it keeps `osp_board.py` as the offline fallback); parallel agents; Docker.

## Steps (small, runnable, verified)

1. **Pre-register:** create this Plan and the M4 Spec; set a kanban row to `doing` with the Spec path; rewrite `.osp/plan.md` and the `state.md` Current-task line. Evidence: files exist; `python scripts/osp_board.py list` shows the row in doing.
2. **Server read:** failing test for `GET /api/board` (rows + counts; missing file → empty board); add `server/board.py` reusing `scripts.osp_board` and the route. Evidence: pytest green.
3. **Server mutations:** failing tests for add (201 / empty → 400), move (200 / bad status → 400 / unknown id → 404), and the done-gate (409 with the missing criteria; file unchanged). Evidence: pytest green.
4. **CLI:** failing node tests for `board` / `board-add` / `board-move` help lines and HTTP error mapping; add the verbs. Evidence: `node --test` green; `roleloader --help` output.
5. **Console:** wire the Board tab (`main.ts`, `index.html`, `types.ts`, `api.ts`) and add `views/board.ts`: four columns, move buttons, add form, inline refusal with the missing criteria. Evidence: `npm run build`; browser smoke pass.
6. **Verification:** full `uv run pytest`, `node --test`, `npm run build`, and a CLI smoke against the running server. Evidence: command output in the transcript.
7. **Write-back:** TRD (module map, API surface, flow, boundaries), README + docs/README, `commands/roleloader.md` (+ `.trae` copy), `python scripts/osp_init.py`, every criterion checked in the Spec and `.osp/plan.md`, kanban row to `done`.

## Completion criteria

- [x] M4 C1 `GET /api/board` serves rows + counts from `.osp/kanban.md`; a missing file is an empty board
- [x] M4 C2 `POST /api/board/tasks` appends a backlog row (201); an empty task is 400
- [x] M4 C3 `POST /api/board/tasks/{id}/move` moves a row; bad status 400; unknown id 404; a gated done move is 409 with the missing criteria and no file change
- [x] M4 C4 `roleloader board`, `board-add`, `board-move` work and appear in `--help`; a refusal surfaces as an error with exit 1
- [x] M4 C5 Console Board tab: four columns, move buttons, add form, inline refusal; build green
- [x] M4 C6 pytest + node tests + existing evals green; CLI and browser evidence recorded
- [x] M4 C7 TRD/README/docs/commands/plan/kanban synced; `osp_init.py` run

## Evidence

- pytest: 51 passed; `node --test`: 17 passed; `python evals/run_evals.py`: 13 passed / 0 failed.
- `npm run build`: console built (`dist/index.html`, `dist/styles.css`, `dist/main.js`); `node --test tests/console.test.mjs`: 6 passed.
- Real CLI: `roleloader board` shows K1–K6 and `backlog 0 · doing 1 · blocked 0 · done 5`; `board-move K6 done` refused with exit 1 and the 11 unchecked Spec criteria (file unchanged).
- Browser smoke on `/#board`: four columns, K6 in Doing, K1–K5 in Done, refused done move inline, empty-task add refused inline, no console errors; screenshot `.screenshots/m4-board.png`.
- Commits: architect `11893e1`, dev `eeb5839`, engineer `25eefc1`.

## Risks

- Two writers (script + server) drift → both use the same `scripts.osp_board` parse/render/gate; the round-trip stays covered by `evals/test_osp_board.py`.
- Concurrent manual edits lose an update → the server re-reads the file per request; accepted at L0 (single local user).
- Console scope creep → only add + move; no edit, delete, or drag-and-drop.
- A refused done move in the browser → inline refusal with the missing criteria and a fresh board read.

## Refs

- Spec: docs/specs/2026-10-28-role-system-m4.md
- ADR: docs/adr/2026-10-23-kanban-board.md
