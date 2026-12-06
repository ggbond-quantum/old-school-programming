# Product structure — OSP role management system

## Information architecture

```mermaid
flowchart TB
  subgraph Data
    R[Role packages roles/]
    DB[(SQLite .osp/roles.db)]
    L[Work logs JSONL .osp/roles/id/]
  end
  subgraph Services
    API[FastAPI server :6677]
    CLI[roleloader Node CLI]
    WF[/osp-workflow/]
  end
  R --> API
  API --> DB
  API --> L
  CLI --> API
  WF --> CLI
```

## Component map

| Component | Owns | Ends where |
|---|---|---|
| `roles/<id>/role.toml` | Profile, activation steps, menu | No database logic |
| `roles/<id>/SKILL.md` | Activation and behavior instructions | No profile duplication |
| `skills/osp-*` | 19 local workflow skills invoked by role menus | Not listed as roles |
| `server/` | API, schema, sync, activation, commit gate | No UI code; API-only |
| `scripts/roleloader.mjs` | CLI verbs, role creation, process control | No SQL; calls the API |
| `commands/roleloader.md` | Slash-command wrapper | Delegates to the CLI |
| `commands/osp-workflow.md` | Stage flow and role dispatch | Delegates to CLI/API |
| `.osp/roles.db` | Runtime index and operational records | Rebuildable from role files |
| `.osp/roles/<id>/worklog.jsonl` | Durable work-log ledger | Append-only, committed |

## Dependencies

- Role package files → `roleloader sync` → server → SQLite. Files are the authoring source; the DB never writes back to TOML.
- Module analysis → the standalone TopoCodology CLI; OSP does not import or ship an analyser.
- `roleloader` → HTTP API for sync/load/create; → OS process APIs for `serve`/`stop`.
- `/osp-workflow` → `roleloader` + API for dispatch, commit gate, logs, and shutdown.
- Commit gate → `git add -- <files>` + `git commit -m` only. No other git verbs; no push.
