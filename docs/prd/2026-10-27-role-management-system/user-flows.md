# User flows — OSP role management system

## Personas

- **Maintainer (Fred):** runs the plugin locally, owns the repo, approves commits, inspects role work and history.
- **OSP beginner:** uses the plugin to learn; reads roles and work logs through `roleloader`/the JSON API (or a host such as Orca).
- **Orchestrator (main agent):** selects roles, dispatches sub-agents, reviews commit requests, closes write-back.
- **Role sub-agent:** adopts one role package, works in small steps, submits a commit request, writes a work log.
- **Role author:** creates or edits a role package through `roleloader new` or by editing TOML/SKILL.md, then syncs.

## Scenarios

- **Inspect a role:** the maintainer runs `roleloader load architect --json` (or reads `roles/architect/`), including principles, activation steps, menu, and the last five logs.
- **Review a day's work:** the beginner queries `GET /api/worklogs?role_id=<id>` or uses a host such as Orca; OSP no longer renders a console.
- **Understand the codebase:** the beginner runs `topo graph --root .` and follows the import edges in the generated report; OSP itself does not render module graphs.
- **Run a task with two roles:** the orchestrator runs `/osp-workflow`; the workflow loads `analyst` and `dev`, dispatches them sequentially, gates both commits, and closes.
- **Create a role:** the role author runs `/roleloader new`, answers the prompts, and sees the new package through `roleloader list`.

## Operation flows

### Workflow dispatch and commit gate

```mermaid
sequenceDiagram
  participant U as User
  participant M as Main agent
  participant S as Role server
  participant R as Role sub-agent
  participant G as Git
  U->>M: /osp-workflow + prompt
  M->>S: GET /api/health
  alt server down
    M->>S: roleloader serve
  end
  M->>S: roleloader load <roles>
  S-->>M: activation bundles
  loop each role (sequential)
    M->>R: dispatch prompt (role + task slice)
    R->>R: work in small steps + tests
    R->>S: POST /api/commits/requests
    M->>S: GET /api/commits/requests?status=pending
    M->>S: POST /api/commits/requests/{id}/approve
    S->>G: git add -- <files> ; git commit
    G-->>S: commit hash
    R->>S: POST /api/worklogs (hash)
  end
  M->>S: POST /api/shutdown (only if started by workflow)
```

### Role creation

```mermaid
flowchart TD
  A[/roleloader new/] --> B{id unique?}
  B -- no --> X[refuse / ask for another id]
  B -- yes --> C[collect profile fields]
  C --> D[collect menu items]
  D --> E[write role.toml + SKILL.md + empty worklog.jsonl]
  E --> F[POST /api/roles/sync]
  F --> G[roleloader lists the new role]
```

### Console (removed)

There is no browser console. `http://127.0.0.1:6677/` returns 404; use `roleloader`, the JSON API, or a host such as Orca.

## Prototype notes

- M1 proves the API and CLI with real commands and tests.
- M2 shipped a console against the M1 API; it was removed on 2026-12-01 (ADR [2026-12-01-remove-console](../../adr/2026-12-01-remove-console.md)).
- M3 wires the workflow; until then `/osp-workflow` keeps its current single-agent behavior.
