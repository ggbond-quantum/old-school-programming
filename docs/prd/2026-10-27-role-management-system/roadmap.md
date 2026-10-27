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
| F12 Docker packaging | medium | low | deferred |

## Milestones

### M1 — Role packages, database, API, roleloader

**Includes:** F1, F2, F3, F4, F5, F6 (API), F7 (ingestion), plus tests and docs.

**Definition of done:**
- 10 role packages + 5 capability docs exist and sync cleanly.
- `.osp/roles.db` schema is created and idempotent.
- The server answers on 6666, serves health/roles/activation/logs/commits/modules/runs/shutdown.
- `roleloader list|sync|load|new|serve|stop` work.
- Work log append writes both SQLite and `.osp/roles/<id>/worklog.jsonl`.
- Commit request approval commits exactly the listed files; rejection and stale-tree paths are tested.
- Module refresh stores a real snapshot of this repo.
- `uv run pytest` and `node --test` pass; evidence is shown.

### M2 — TypeScript console

**Includes:** F8, F9, F10; role profiles, work-log list, constellation, module graph.

**Definition of done:**
- The console loads at `http://127.0.0.1:6666/` and renders the real M1 data.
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

## Deferred

- **Docker packaging (F12):** the user plans future deployment; the server keeps `OSP_ROLE_PORT` and `OSP_ROLE_DB` overridable so a container needs no code change.
- **Editing roles in the console:** read-only in this scope; role authoring stays in `roleloader new` and TOML.
- **Remote/multi-user access and auth:** localhost only.
- **Semantic memory, embeddings, consolidation:** explicitly out of scope; this is a work-log and module inspector, not a Hindsight memory engine.
- **Cross-language module analysis:** import-level Python graph only.
