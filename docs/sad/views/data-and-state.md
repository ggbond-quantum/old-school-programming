---
type: sad
version: 0.7.0
applies_to: 0.7.0
---

# Views — Data and State

> Up: [index.md](../index.md) · Runtime context: [06 Runtime view](../06_runtime_view.md)

This view is the entry point for the data/state model and the future home of
data-flow views. A formal DFD may add Mermaid or PlantUML assets, but this
Markdown page stays the readable entry point.

## Truth hierarchy

| Layer | File | Answers | On conflict |
|---|---|---|---|
| 1 | `docs/**` | What was decided, what the spec is | Highest |
| 2 | `.osp/roles/*/worklog.jsonl` | Who did what, evidence, where the session is | Next |
| 3 | `.osp/kanban.md` | Where the work item stands now | Align with layers 1–2 |
| 4 | Inbox / docs index / state / attention ledger / Orca | Queues and derived views | Lowest; rebuildable ones follow the rules |

When the same fact conflicts, the higher layer wins. Examples:

- Docs index disagrees with a document → the document wins; rebuild the index.
- Orca state disagrees with the worklog → the worklog wins.
- Kanban disagrees with the primary document → the document wins; correct the
  kanban.

## Directory layout

```text
<repo>/
├─ docs/                          # truth: durable documents
│  ├─ sad/                        # living architecture
│  ├─ adr/ prd/ specs/ trd/ algorithms/ plans/
│  ├─ meetings/                   # roundtable minutes (type: minutes)
│  └─ README.md                   # document-type contract
├─ roles/<id>/                    # truth: role personas (OSP bundle)
│  └─ SOUL.md
├─ experiments/K<n>-<slug>/       # experiment instrument, analysis, results, evidence.json
└─ .osp/
   ├─ roles/<id>/
   │  ├─ worklog.jsonl            # truth: activity and decision ledger (committed)
   │  └─ worklog.lock             # ignored
   ├─ kanban.md                   # truth: coarse work-item status
   ├─ inbox.jsonl                 # queue: attention tickets (transient)
   ├─ docs/index.jsonl            # derived: document index
   ├─ state.md                    # derived: current route-lead state
   ├─ plan.md                     # session checklist (mirrors the active Spec)
   ├─ capabilities.md             # generated: capability inventory
   ├─ context/                    # route-lead-curated: digests, scans, injection manifests
   │  ├─ manifests/<role>.json    # per-role worklog record selectors (cap 20; committed)
   │  └─ scans/K<n>-*.md          # refactor discovery notes (T-large)
   ├─ experiments/K<n>/runs/      # experiment raw data (ignored; hashes in the manifest)
   ├─ commit-request.json         # gate input
   └─ commit-history/             # gate archive

~/.osp/attention.jsonl             # the only cross-project state: attention slot ledger
```

Role definitions live in `roles/<id>/`; `.osp/roles/<id>/` holds only the worklog
and its lock.

## Data/state map

```mermaid
flowchart LR
    subgraph Truth[Truth]
        Docs[docs/**]
        Worklogs[.osp/roles/*/worklog.jsonl]
        Kanban[.osp/kanban.md]
    end
    subgraph Queue[Queues]
        Inbox[.osp/inbox.jsonl]
        Ledger[~/.osp/attention.jsonl]
    end
    subgraph Derived[Derived / rebuildable]
        Index[.osp/docs/index.jsonl]
        State[.osp/state.md]
        Plan[.osp/plan.md]
        Context[.osp/context/]
    end
    Docs -->|front-matter| Index
    Worklogs -->|recent activity| State
    Kanban -->|status| State
    Inbox -->|open tickets| State
    Ledger -->|slots| State
    Docs -->|active Spec| Plan
    Worklogs -->|evidence| Index
```

## File contracts

### `kanban.md` (route lead writes, committed)

```text
| id | task | type | status | primary_doc | updated | note | parent |
```

- `type`: feature / bug / experiment / mvp / legacy.
- `status`: backlog / doing / blocked / parked / done.
- `primary_doc`: path to the Spec (never the SAD); an ADR or Algorithm Note is a
  manual decision document.
- `parent`: the parent `K<n>` for a child work item; empty for a top-level item.
- The done gate is type-aware, not a checkbox count. A parent row cannot move to
  `done` while any child row is not `done`.

### `inbox.jsonl` (route lead writes, not committed)

Append-only ticket events. Fields and lifecycle are in
[06 Runtime view](../06_runtime_view.md). Events: `opened / answered / expired /
withdrawn / superseded`. Tickets answered or expired more than 7 days ago move
to `.osp/inbox.archive.jsonl` to keep the active file small.

### `docs/index.jsonl` (route lead writes, not committed)

```json
{"ts":"...","event":"created|updated|accepted|superseded","doc":"docs/specs/x.md","doc_id":"spec-2026-12-02-x","work_item":"K37","type":"spec","status":"draft","supersedes":null,"owner":"pm","created":"2026-12-02","rev":"sha256:..."}
```

SAD entries add `type: sad`, `status: living`, `work_item: null`, and the
`version`/`applies_to` pair. Derived cache; when it disagrees with a document,
the document wins; rebuild fixes it.

### `worklog.jsonl` (each role writes, committed, append-only)

```json
{"date":"2026-12-06T11:56","role_id":"engineer","item":"K68","summary":"...","files":["a","b"],"commit":"abc1234","evidence":"pytest -q -> 10 passed","session":"docs/specs/x.md","spec":"docs/specs/x.md","orca_session_id":"orca:run/<run>/dispatch/<id>","worktree_id":"","decision":"D12=accept"}
```

Schema v2 contract: `skills/osp-workflow/worklog.md`. `role_id`, `orca_session_id`,
and `worktree_id` are auto-filled by the writer; `commit` replaces
`commit_hash` and `date` is a minute-stamp. Each role has a lock file; no bare
concurrent writes. Legacy lines (`date / summary / files / commit_hash /
run_id` / `session_ref` / date-only) are never rewritten; readers normalize
both shapes through `scripts/osp_worklog.py::normalize_record`; a line without
`item` is treated as `legacy/unknown`.

### Document front-matter (producing specialist writes, committed)

```yaml
---
id: spec-2026-12-02-x
type: spec
work_item: K37
status: draft
supersedes: null
owner: pm
created: 2026-12-02
---
```

This is the precondition for rebuilding the docs index. Legacy documents are not
rewritten; the index marks them `status: legacy`. A Bug Spec adds `severity`,
`size`, and `size_history`; an Experiment Spec adds `mode`, `frozen_at`, and
`protocol_source`. Minutes add `type: minutes` with `date` and an optional
`work_item`. The SAD uses `type: sad`, `version`, `applies_to` instead.

### `state.md` (route lead writes, not committed)

Keep the three-line status; add `checkpoint`, `slots`, `queue`, `enforcement`
(OBSERVING / ARMED), and `health` (watchdog results).

### `plan.md` (route lead writes, not committed)

Keep the existing format; add a metadata block: `item / type / owner /
attention_budget` (plus `severity` and `route` for a Bug). The Stop hook reads
only this file.

### `~/.osp/attention.jsonl` (all route leads write, cross-project)

```json
{"ts":"...","event":"reserve|release|expire","slot_id":"...","project_id":"...","item":"K37","ticket":"D12","expires_at":"...","reason":"..."}
```

Only scheduling metadata, never project content. Writes use
`~/.osp/attention.lock`. If unwritable, fall back to a project-local ledger and
warn.

### `commit-request.json` (producing role writes, not committed)

```json
{
  "role": "engineer",
  "item": "K37",
  "session": "docs/specs/<file>.md",
  "message": "fix: example",
  "files": ["path/a.py", "tests/test_a.py"],
  "evidence": "pytest -q -> 10 passed",
  "status": "approved"
}
```

The commit gate verifies that the work item exists and is `doing`, that the
request is approved, that evidence is non-empty, and that the staged files match
exactly.

## Write ownership and concurrency

| File | Writer | Lock |
|---|---|---|
| `docs/**` | The responsible specialist | Normal Git flow |
| `experiments/**` | Engineer | Normal Git flow |
| `.osp/experiments/**` | Engineer | Ignored raw data |
| `.osp/roles/*/worklog.jsonl` | The role itself | Per-role lock file |
| `.osp/kanban.md` | route lead | Route-lead lock |
| `.osp/inbox.jsonl` | route lead | Route-lead lock |
| `.osp/docs/index.jsonl` | route lead | Route-lead lock |
| `.osp/state.md` / `.osp/plan.md` | route lead | Route-lead lock |
| `~/.osp/attention.jsonl` | All route leads | Global lock |
| `.osp/commit-request.json` | Worker lead | Commit gate |

Principle: **one writer per file**. `.osp/` state belongs to the route lead,
`docs/` to specialists, worklogs to the role itself.

## Rebuild rules

| File | Rebuildable? | How |
|---|---|---|
| Docs index | Yes | Scan front-matter + git log |
| `.osp/context/scans/` | Yes | Re-run the refactor discovery |
| `state.md` | Yes | Kanban + recent worklog + inbox |
| Attention ledger | Yes | Fold events; if lost, rebuild from work items in human-facing stages across projects |
| Inbox | No | Losing it only loses open tickets; re-open from `blocked` work items; no wrong decisions result |
| Kanban | No | Small and committed |
| `experiments/` | No | Evidence; a new run creates new evidence, never reconstruct from memory |
| SAD | No | Living document; Git history is the change log; never regenerate from a cache |

## State lifecycles

### Ticket

```text
opened → answered
   ├→ expired      (two-way, human_required=false only)
   ├→ withdrawn
   └→ superseded
```

Current state = the last event for the same ticket id. Tickets are never
deleted.

### Work item

```text
backlog → doing ⇄ blocked
             │  ⇅
          parked
             │
           done
```

`backlog → done` is not allowed. `doing` covers any active stage; the exact
stage is in the front-matter.

### Slot

```text
reserve → release
        └→ expire
```

A slot is released on answered, accepted, parked, or closed. The global ledger
is machine-local; project content stays in the project's `.osp/`.

## Migration and legacy rules

- **Role layout:** definitions in `roles/<id>/`; worklogs in
  `.osp/roles/<id>/worklog.jsonl`. Never rewrite legacy worklog lines.
- **Legacy documents:** do not rewrite; mark `legacy` in the index; new
  documents require front-matter.
- **Legacy kanban:** K1–K36 are `type=legacy`, `status=done`; do not backfill
  types or links; K37 onward uses the new schema.
- **Legacy roles:** the retired `dev` package was removed in K106;
  `osp-architect` was merged into `architect` (K79) and its package removed.
- **Legacy data:** `.osp/roles.db` was removed in K81 (client decision); no
  reader depended on it, and the durable audit trail lives in the tracked
  worklogs and specs.
- **Archived TRD:** the project-level TRD 01–07 moved to
  `docs/trd/archive/2026-12-02-super-agent-workflow/`; the redirect README points
  here and to the SAD.

## Install manifest (`.osp/install.json`)

- Written by `osp_install.py`: `version`, `osp_root`, `scope`, `agents`,
  `hooks`, `plugin_native`, `git_hooks`.
- `scope` is `project` or `user`; user scope writes no project manifest.
- `hooks` lists installer-written host configs; `plugin_native` lists hosts
  whose hooks ship with the plugin and must not be double-written.

## .gitignore contract

- `osp-init` provisions exactly one managed block in the project-root
  `.gitignore`:

  ```text
  >> OSP Plugin
  .osp/*
  !.osp/kanban.md
  !.osp/plan.md
  !.osp/roles/
  .osp/roles/*/worklog.lock
  << OSP Plugin
  ```

  `.osp/*` keeps the runtime state machine-local, and the re-inclusions keep
  the board, the session plan, and the role worklogs tracked so they sync with
  the repository. Git cannot re-include a file whose parent directory is
  excluded, so the block never ignores `.osp/` itself. The legacy per-file list
  and the short-lived whole-directory block are replaced by this block on the
  next init; user-authored lines are untouched.
- A standalone user `.osp/` line defeats the re-inclusions; init reports it
  and never removes it.
- Track `roles/**` (role personas shipped in the bundle) and `docs/**`.
- Track `experiments/**` except large or sensitive run outputs; ignore
  `.osp/experiments/**`.
- Keep `plugin/` (generated) ignored.
