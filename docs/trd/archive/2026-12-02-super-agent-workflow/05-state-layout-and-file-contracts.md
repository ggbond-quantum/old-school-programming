---
id: trd-super-agent-workflow-05-state-layout-and-file-contracts
type: trd
work_item: K37
status: draft
supersedes: null
owner: architect
created: 2026-12-02
---

# 05 State Layout and File Contracts

> Up: [index.md](index.md) · Previous: [04 Execution Protocol and Orca Mapping](04-execution-and-orca.md) · Next: [06 Failure Handling and Watchdog](06-failure-handling-and-watchdog.md)

## Directory Layout

```
<repo>/
├─ docs/                          # truth: durable documents
│  ├─ prd/ trd/ specs/ adr/ algorithms/ plans/
│  └─ README.md
├─ roles/<id>/                    # truth: role definitions
│  ├─ role.toml
│  ├─ SKILL.md
│  └─ SOUL.md
├─ experiments/K<n>-<slug>/       # experiment instrument, analysis, results, evidence.json
└─ .osp/
   ├─ roles/<id>/
   │  ├─ worklog.jsonl            # truth: activity and decision ledger (committed)
   │  └─ worklog.lock             # ignored
   ├─ kanban.md                   # truth: coarse work-item status
   ├─ inbox.jsonl                 # queue: attention tickets (transient)
   ├─ docs/index.jsonl            # derived: document index
   ├─ state.md                    # derived: current AM state
   ├─ plan.md                     # session checklist (mirrors the active Spec)
   ├─ capabilities.md             # generated: capability table
   ├─ context/                    # rebuildable: digests and per-item scans
   │  └─ scans/K<n>-*.md          # impact and architecture scans (Bug T-large)
   ├─ experiments/K<n>/runs/      # experiment raw data (ignored; hashes in the manifest)
   ├─ commit-request.json         # gate input
   └─ commit-history/             # gate archive

~/.osp/attention.jsonl             # the only cross-project state: attention slot ledger
```

Role definitions live in `roles/<id>/`; `.osp/roles/<id>/` holds only the worklog
and its lock.

## Truth Hierarchy

| Layer | File | Answers | On conflict |
|---|---|---|---|
| 1 | `docs/**` | What was decided, what the spec is | Highest |
| 2 | `.osp/roles/*/worklog.jsonl` | Who did what, evidence, where the session is | Next |
| 3 | `.osp/kanban.md` | Where the work item stands now | Align with layers 1–2 |
| 4 | inbox / docs index / state / attention ledger / Orca | Queues and derived views | Lowest; rebuildable ones follow the rules, losing the inbox only loses open tickets |

When the same fact conflicts, the higher layer wins. For example, docs index disagrees with a document → the document wins and the index is rebuilt; Orca state disagrees with worklog → the worklog wins.

## File Contracts

### `kanban.md` (AM writes, committed)

```
| id | task | type | status | primary_doc | updated | note | parent |
```

- `type`: feature / bug / experiment / architecture / algorithm / legacy
- `status`: backlog / doing / blocked / parked / done
- `primary_doc`: path to the Spec, ADR, or Algorithm Note
- `parent`: the parent `K<n>` for a child work item (Feature, Bug, Experiment); empty for a top-level item
- The done gate is type-aware, not a checkbox count. A parent row cannot move to
  `done` while any child row is not `done`.

### `inbox.jsonl` (AM writes, not committed)

Fields in [03 Attention Protocol](03-attention-protocol.md). Events: `opened / answered / expired / withdrawn / superseded`. Tickets answered or expired more than 7 days ago move to `.osp/inbox.archive.jsonl` to keep the active file small.

### `docs/index.jsonl` (AM writes, not committed)

```json
{"ts":"...","event":"created|updated|accepted|superseded","doc":"docs/specs/x.md","doc_id":"spec-2026-12-02-x","work_item":"K37","type":"spec","status":"draft","rev":"<commit>","actor":"r-analyst"}
```

Derived cache; when it disagrees with a document, the document wins; rebuild fixes it.

### `worklog.jsonl` (each role writes, committed, append-only)

```json
{"date":"2026-12-02","item":"K37","summary":"...","files":["a","b"],"commit_hash":"abc","session":"docs/specs/x.md","session_ref":"orca:run/<run>/dispatch/<id>","evidence":"pytest -q -> 10 passed","decision":"D12=accept"}
```

Add `item` and `session_ref`: the former aggregates by work item, the latter locates the session. Each role has a lock file; no bare concurrent writes.

Legacy lines use `date / summary / files / commit_hash / run_id`; **do not rewrite history**. Readers tolerate missing fields; a line without `item` is treated as `legacy/unknown`.

### Document front-matter (producing specialist writes, committed)

```yaml
---
id: spec-2026-12-02-x
type: spec
work_item: K37
status: draft
supersedes: null
owner: r-analyst
created: 2026-12-02
---
```

This is the precondition for rebuilding the docs index. Legacy documents are not rewritten; the index marks them `status: legacy`. A Bug Spec adds the additive keys `severity`, `size`, and `size_history`; an Experiment Spec adds `mode`, `frozen_at`, and `protocol_source`. No other artifact type uses them.

### `state.md` (AM writes, not committed)

Keep the three-line status; add `checkpoint` (last checkpoint time), `slots` (current usage), `queue` (attention queue depth), `enforcement` (OBSERVING / ARMED), `health` (watchdog results).

### `plan.md` (AM writes, not committed)

Keep the existing format; add a metadata block: `item / type / owner /
attention_budget` (plus `severity` and `route` for a Bug). The Stop hook
continues to read only this file.

### `~/.osp/attention.jsonl` (all AMs write, cross-project)

```json
{"ts":"...","event":"reserve|release|expire","slot_id":"...","project_id":"...","item":"K37","ticket":"D12","expires_at":"...","reason":"..."}
```

Only scheduling metadata, never project content. Writes use `~/.osp/attention.lock`. If unwritable, fall back to a project-local ledger and warn.

### `commit-request.json` (producing role writes, not committed)

Add `item: K37` to the existing fields; the commit gate verifies that the work item exists and is `doing`.

## Write Ownership and Concurrency

| File | Writer | Lock |
|---|---|---|
| `docs/**` | The responsible specialist | Normal Git flow |
| `experiments/**` | Engineer | Normal Git flow |
| `.osp/experiments/**` | Engineer | Ignored raw data |
| `.osp/roles/*/worklog.jsonl` | The role itself | Per-role lock file |
| `.osp/kanban.md` | AM | AM lock |
| `.osp/inbox.jsonl` | AM | AM lock |
| `.osp/docs/index.jsonl` | AM | AM lock |
| `.osp/state.md` / `.osp/plan.md` | AM | AM lock |
| `~/.osp/attention.jsonl` | All AMs | Global lock |
| `.osp/commit-request.json` | Producing role | Commit gate |

Principle: **one writer per file**. `.osp/` state belongs to the AM, `docs/` to specialists, worklogs to the role itself.

## Rebuild Rules

| File | Rebuildable? | How |
|---|---|---|
| docs index | Yes | Scan front-matter + git log |
| `.osp/context/scans/` | Yes | Re-run the impact analysis or full-repo scan |
| state.md | Yes | kanban + recent worklog + inbox |
| attention ledger | Yes | Fold events; if lost, rebuild from work items in human-facing stages across projects |
| inbox | No | Losing it only loses open tickets; re-open from `blocked` work items; no wrong decisions result |
| kanban | No | Small and committed |
| `experiments/` | No | Evidence; a new run creates new evidence, never reconstruct from memory |

## Migration Strategy

- **Role layout**: role definitions live in `roles/<id>/` (`role.toml`, `SKILL.md`, `SOUL.md`); worklogs live in `.osp/roles/<id>/worklog.jsonl`. The Phase 0/1 migration moved definitions under `.osp/roles/`; the corrected contract moves them back and keeps only worklogs under `.osp/roles/`. Never rewrite legacy worklog lines.
- **Legacy documents**: do not rewrite; mark `legacy` in the index; new documents require front-matter.
- **Legacy kanban**: mark K1–K36 `type=legacy`, `status=done`; do not backfill types or links; K37 onward uses the new schema.
- **Legacy roles**: add `am` and `algo-designer`; mark `dev` and `osp-architect` inactive; keep all worklogs.
- **Legacy skills**: rewrite `osp-workflow` as the AM playbook; adapt `osp-board` to the new schema; add front-matter to `osp-doc` templates; add attention/triage skills.
- **Legacy data**: `.osp/roles.db` stays frozen; no migration.

## `.gitignore` Changes

- Track `roles/**` and `.osp/roles/**/worklog.jsonl`; ignore `.osp/roles/**/worklog.lock`.
- Track `experiments/**` except large or sensitive run outputs; ignore
  `.osp/experiments/**`.
- Keep ignoring `.osp/roles.db` / `-wal` / `-shm`.
- Keep ignoring `.osp/state.md`, `.osp/plan.md`, `.osp/inbox.jsonl`, `.osp/docs/index.jsonl`.
