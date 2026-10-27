# Roadmap — OSP role management system

## Priority matrix

| Feature | Value | Cost | Order |
|---|---|---|---|
| F1 Role packages + migration | high | medium | 1 |
| F2 SQLite schema | high | low | 2 |
| F3 Local server | high | medium | 3 |
| F5 Activation bundle | high | low | 4 |
| F4 roleloader | high | medium | 5 |
| F6 Work logs + commit gate | high | high | 6 |
| F7 Module snapshot | high | medium | 7 |
| F8 Profile + list console | high | medium | 8 |
| F9 Constellation view | high | high | 9 |
| F10 Module graph view | high | high | 10 |
| F11 Workflow dispatch | high | high | 11 |
| F13 Kanban in the local server | high | medium | 12 |
| F12 Docker packaging | medium | low | deferred |

## Milestones

### M1 — Role packages, database, API, roleloader

**Includes:** F1, F2, F3, F4, F5, F6 (API), F7 (ingestion), plus tests and docs.

**Definition of done:**
- 10 role packages + 5 capability docs exist and sync cleanly.
- `.osp/roles.db` schema is created and idempotent.
- The server answers on 6677, serves health/roles/activation/logs/commits/modules/runs/shutdown.
- `roleloader list|sync|load|new|serve|stop` work.
- Work log append writes both SQLite and `.osp/roles/<id>/worklog.jsonl`.
- Commit request approval commits exactly the listed files; rejection and stale-tree paths are tested.
- Module refresh stores a real snapshot of this repo.
- `uv run pytest` and `node --test` pass; evidence is shown.

### M2 — TypeScript console

**Includes:** F8, F9, F10; role profiles, work-log list, constellation, module graph.

**Definition of done:**
- The console loads at `http://127.0.0.1:6677/` and renders the real M1 data.
- Constellation: zoom, pan, hover, click, role filter, edge-type toggle, stable layout.
- Module graph: community clusters, purposes, reference arrows, hub glow, search, hover.
- Empty/error states are visible and honest.
- Browser verification with screenshots is recorded.

### M3 — Workflow dispatch

**Includes:** F11 plus README/docs updates and the `/roleloader` command copy.

**Definition of done:**
- `/osp-workflow` starts the server only when needed, loads roles, dispatches sequentially, gates commits, writes logs, and stops the server it started.
- One real two-role run is recorded with two approved commits and two logs.
- The existing requirement/bug lines and evidence gate still work.
- Commands are synced to `commands/` and `.trae/commands/`.

### M4 — Kanban in the local server

**Includes:** F13 — board endpoints, `roleloader` board verbs, and the console Board tab; `.osp/kanban.md` stays canonical.

**Definition of done:**
- `GET /api/board` returns rows plus one count per status from `.osp/kanban.md` (re-read per request); a missing file is an empty board, not an error.
- `POST /api/board/tasks` appends a backlog row with an auto id and optional spec path (201); an empty task is 400.
- `POST /api/board/tasks/{id}/move` moves a row; a bad status is 400, an unknown id 404, and a gated done move is 409 with the missing Spec criteria and no file change.
- `roleloader board`, `board-add`, and `board-move` work and appear in `--help`; a refused move exits 1.
- The console Board tab shows four columns, cards with id/task/spec/updated/note, move buttons, and an add form; `cd console && npm run build` stays green.
- `tests/test_board.py` and the node tests cover read, add, move, the gate, 400, and 404; existing pytest, `node --test`, and evals stay green.
- TRD (module map, API surface, board flow, console boundary), README, `docs/README.md`, and `commands/roleloader.md` (+ `.trae` copy) are updated; board mutations are never auto-committed.

## Deferred

- **Docker packaging (F12):** the user plans future deployment; the server keeps `OSP_ROLE_PORT` and `OSP_ROLE_DB` overridable so a container needs no code change.
- **Editing roles in the console:** read-only in this scope; role authoring stays in `roleloader new` and TOML.
- **Remote/multi-user access and auth:** localhost only.
- **Semantic memory, embeddings, consolidation:** explicitly out of scope; this is a work-log and module inspector, not a Hindsight memory engine.
- **Cross-language module analysis:** import-level Python graph only.
