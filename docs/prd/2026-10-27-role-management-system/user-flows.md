# User flows — OSP role management system

## Personas

- **Maintainer (Fred):** runs the plugin locally, owns the repo, approves commits, inspects role work and module structure.
- **OSP beginner:** uses the plugin to learn; needs the console to explain who did what and how modules connect.
- **Orchestrator (main agent):** selects roles, dispatches sub-agents, reviews commit requests, closes write-back.
- **Role sub-agent:** adopts one role package, works in small steps, submits a commit request, writes a work log.
- **Role author:** creates or edits a role package through `roleloader new` or by editing TOML/SKILL.md, then syncs.

## Scenarios

- **Inspect a role:** the maintainer opens the console, selects "Winston — System Architect", reads principles, activation steps, menu, and the last five logs.
- **Review a day's work:** the beginner opens the work-log list, filters by role, and switches to the constellation to see which roles cluster around shared files.
- **Understand the codebase:** the beginner opens the module graph, searches for `osp_graph`, and follows its import edges to see what it depends on.
- **Run a task with two roles:** the orchestrator runs `/osp-workflow`; the workflow loads `analyst` and `dev`, dispatches them sequentially, gates both commits, and closes.
- **Create a role:** the role author runs `/roleloader new`, answers the prompts, and sees the new package in the console.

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
  F --> G[console shows the new role]
```

### Console navigation

1. Open `http://127.0.0.1:6677/`.
2. Choose Roles / Work logs / Modules.
3. Roles: card grid → detail panel → recent logs.
4. Work logs: list filters → click a row → constellation highlight; toggle "constellation" for the graph.
5. Modules: search → hover a node (purpose, community, degree) → click to pin its reference edges.

## Prototype notes

- M1 proves the API and CLI with real commands and tests; no browser UI yet.
- M2 ships the console against the M1 API; the visual reference is the user's Hindsight screenshot (dark canvas, colored glowing nodes, thin colored links, stable layout).
- M3 wires the workflow; until then `/osp-workflow` keeps its current single-agent behavior.
