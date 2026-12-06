# Spec: Role system milestone M4 — kanban in the local server

- Date: 2026-10-28
- Status: satisfied
- traces_to: PRD docs/prd/archive/2026-10-27-role-management-system/ (F13)
- Tech refs: TRD docs/trd/archive/2026-10-27-role-management-system/

## Background

Phase 4's kanban lives in a committed markdown file and is driven by `scripts/osp_board.py`. The role server already exposes roles, work logs, commits, runs, and modules. M4 makes the board a server citizen: HTTP endpoints, `roleloader` verbs, and a console Board tab. `.osp/kanban.md` remains canonical — no SQLite migration, and the done-gate and the commit gate are unchanged.

## Acceptance criteria

- [x] C1 `GET /api/board` returns rows plus one count per status from `.osp/kanban.md` (re-read per request); a missing board file returns an empty board, not an error.
- [x] C2 `POST /api/board/tasks` appends a backlog row with an auto id and optional spec path and returns 201; an empty task returns 400.
- [x] C3 `POST /api/board/tasks/{id}/move` moves a row; an unknown status returns 400, an unknown id 404; a done move whose Spec still has `- [ ]` criteria returns 409 with the missing items in the detail and leaves the file unchanged.
- [x] C4 `roleloader board [--json]`, `board-add "task" [--spec path]`, and `board-move <id> <status>` call the API and appear in `--help`; a refused move prints the reason and exits 1.
- [x] C5 The console gains a Board tab from `/api/board`: four columns (backlog / doing / blocked / done), cards with id, task, spec, updated, note; move buttons and an add-task form; a refused done move shows the missing criteria inline and re-reads the board. `cd console && npm run build` stays green.
- [x] C6 `tests/test_board.py` covers read, add, move, the gate, 400, and 404 in a temp root; node tests cover the new verbs and help; existing pytest, `node --test`, and evals stay green.
- [x] C7 TRD (module map, API surface, board flow, console boundary), README, `docs/README.md`, and `commands/roleloader.md` (+ `.trae` copy) are updated; `python scripts/osp_init.py` runs after the new files; browser evidence is saved under `.screenshots/` (gitignored); the kanban row moves to `done`.

## Write-back check

- [x] Architecture or conventions changed? → TRD board endpoints, `server/board.py` row, console boundary ("read-only except board add/move").
- [x] Commands changed? → `commands/roleloader.md` + `.trae` copy.
- [x] New decision made? → No new ADR; ADR 2026-10-23-kanban-board stays binding (markdown canonical, gate in the mutation path).
- [x] Project structure changed? → `python scripts/osp_init.py`; kanban row to `done`.

## Out of scope

- Moving board storage into SQLite (markdown stays canonical per ADR 2026-10-23-kanban-board).
- Drag-and-drop, edit/delete rows, or multi-user access.
- Auto-committing board mutations (they still pass through the commit gate when committed at all).
- AI-generated task text.
