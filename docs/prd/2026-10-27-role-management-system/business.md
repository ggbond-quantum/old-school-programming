# Business plan — OSP role management system

## Background & problem

OSP originally had four thin role cards (`roles/analyst.md`, `architect.md`, `engineer.md`, `reviewer.md`) that the single-agent workflow read by path. That was enough to name a hat, but not enough to run a role system:

- **Profiles are shallow.** There is no place for a persona, icon, communication style, principles, activation steps, or a capability menu. Rich BMAD personas live outside the plugin and cannot be selected by the workflow.
- **Work is not attributable.** Git history shows what changed, never which role did it or why. Work logs live in the user's head, not in a queryable record.
- **Module structure is static.** `/osp-graph` writes a mermaid file; users cannot pan, zoom, inspect purposes, or follow reference relations.
- **Role loading is manual.** Nothing loads a role's recent logs and ADRs before work starts; every sub-agent rediscovers context.
- **The workflow is serial by design.** Phase 5 needs one sub-agent per selected role, with a commit gate so a role cannot write history unreviewed.

The user's Obsidian notes (`AI Agent 角色档案.md`, `AI Agent 角色记忆.md`) fix the profile fields, the `customize.toml` + `SKILL.md` package shape, the work-log keys, and the activation steps. The reference UI is Hindsight's Constellation view: dark canvas, force layout, brightness by connectivity, edge colors by relation type, stable positions, zoom/pan/hover.

## Goals / Non-goals

- **Goals**
  - 10 role packages: 6 BMAD-derived personas (`analyst`, `architect`, `builder`, `dev`, `pm`, `ux-designer`) plus 4 OSP stage roles (`osp-analyst`, `osp-architect`, `engineer`, `reviewer`).
  - 19 local workflow skills under `skills/osp-*/`, ported from BMAD and rewritten for OSP documents, kanban, and TDD; role menus point only at local skills.
  - A local server on port 6666 that stores role profiles, work logs, commit requests, and module snapshots in SQLite.
  - A read-only console to inspect role profiles, work logs (list + constellation), and the module graph.
  - A `roleloader` command that syncs files to the database and loads or creates roles.
  - A workflow that starts the server on demand, loads roles, dispatches one sub-agent per role, gates each commit, writes a work log, and stops the server if it started it.
- **Non-goals**
  - Authentication, multi-user accounts, or remote access. The server binds to localhost only.
  - A Hindsight clone: no LLM inference, embedding, semantic recall, consolidation, or memory decay. "Constellation" is a visualization of work logs, not a memory engine.
  - Editing role profiles from the console (the console is read-only in this scope).
  - Pushing to a remote repository. The commit gate never runs `git push`.
  - Cross-language module analysis. Module data is the existing import-level graph.
  - Docker delivery now. The design stays Docker-ready; packaging is deferred.

## Business flow

```mermaid
flowchart LR
  U[User prompt] --> W[Updated /osp-workflow]
  W --> S{Server healthy on 6666?}
  S -- no --> START[roleloader serve]
  S -- yes --> LOAD
  START --> LOAD[roleloader load/new]
  LOAD --> A1[Sub-agent role A]
  LOAD --> A2[Sub-agent role B]
  A1 --> CR1[Commit request]
  A2 --> CR2[Commit request]
  CR1 --> GATE{Main agent approves?}
  CR2 --> GATE
  GATE -- yes --> COMMIT[Server commits listed files]
  GATE -- no --> FIX[Role fixes and resubmits]
  COMMIT --> LOG[Write work log + JSONL]
  LOG --> CLOSE[Write-back close-out]
  FIX --> GATE
  CLOSE --> STOP[Stop server if workflow started it]
```

## Success metrics

- `roleloader sync` imports all 10 role packages with 0 errors; a second run reports 0 added / 0 updated.
- `GET /api/health` answers on port 6666; `POST /api/shutdown` stops the process.
- The console renders 10 role profiles, at least 3 work logs, and a module graph with purposes and reference edges.
- A workflow run with two roles produces two approved commits and two work-log rows, each carrying the commit hash.
- `uv run pytest` and the Node test suite pass; the evidence is shown in the transcript.
