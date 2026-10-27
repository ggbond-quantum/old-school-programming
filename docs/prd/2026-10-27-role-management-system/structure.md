# Product structure — OSP role management system

## Information architecture

```mermaid
flowchart TB
  subgraph Data
    R[Role packages roles/]
    DB[(SQLite .osp/roles.db)]
    L[Work logs JSONL .osp/roles/id/]
    MG[Module snapshot]
  end
  subgraph Services
    API[FastAPI server :6666]
    CLI[roleloader Node CLI]
    WF[/osp-workflow/]
  end
  subgraph Views
    C1[Role profiles]
    C2[Work-log list]
    C3[Constellation]
    C4[Module graph]
  end
  R --> API
  API --> DB
  API --> L
  API --> MG
  CLI --> API
  WF --> CLI
  API --> C1
  API --> C2
  API --> C3
  API --> C4
```

## Component map

| Component | Owns | Ends where |
|---|---|---|
| `roles/<id>/role.toml` | Profile, activation steps, menu | No database logic |
| `roles/<id>/SKILL.md` | Activation and behavior instructions | No profile duplication |
| `skills/osp-*` | 19 local workflow skills invoked by role menus | Not listed as roles |
| `server/` | API, schema, sync, activation, commit gate, module ingestion | No UI code |
| `console/` (TypeScript) | Read-only views and graph rendering | Calls the API only |
| `scripts/roleloader.mjs` | CLI verbs, role creation, process control | No SQL; calls the API |
| `commands/roleloader.md` | Slash-command wrapper | Delegates to the CLI |
| `commands/osp-workflow.md` | Stage flow and role dispatch | Delegates to CLI/API |
| `.osp/roles.db` | Runtime index and operational records | Rebuildable from role files |
| `.osp/roles/<id>/worklog.jsonl` | Durable work-log ledger | Append-only, committed |

## Dependencies

- Role package files → `roleloader sync` → server → SQLite. Files are the authoring source; the DB never writes back to TOML.
- Server → `scripts/osp_graph.py` (`extract_imports`, `louvain`, `pagerank`, `split_nodes`) for module snapshots. The graph tool never depends on the server.
- Console → HTTP API only. It has no database access and no file access.
- `roleloader` → HTTP API for sync/load/create; → OS process APIs for `serve`/`stop`.
- `/osp-workflow` → `roleloader` + API for dispatch, commit gate, logs, and shutdown.
- Commit gate → `git add -- <files>` + `git commit -m` only. No other git verbs; no push.
