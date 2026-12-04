---
id: trd-super-agent-workflow-01-object-model
type: trd
work_item: K37
status: draft
supersedes: null
owner: architect
created: 2026-12-02
---

# 01 Object Model

> Up: [index.md](index.md) · Next: [02 Lifecycle and Stage Gates](02-lifecycle-and-gates.md)

## The Six Objects

The system has exactly six objects. The first five are durable or semi-durable; the gate is a behavioral object.

| Object | Identifier | Persistence | Owner | Purpose |
|---|---|---|---|---|
| Work Item | `K<n>` | [kanban.md](../../../../.osp/kanban.md) row + primary document front-matter | AM (account) / stage role (content) | Unit of continuity and scheduling; a logical object assembled from files |
| Decision Ticket | `D<n>` | `.osp/inbox.jsonl` | Requesting specialist / AM records | The only thing allowed to consume human attention |
| Task | Orca dispatch id | Orca run/task (transient) + worklog | AM dispatches / worker executes | Self-contained brief; no third index |
| Artifact | Path + front-matter id | `docs/` + `.osp/docs/index.jsonl` (derived) | pm / r-analyst / architect / algo-designer | PRD / TRD / Spec / ADR / Algorithm Note |
| Evidence | Commit hash + command | worklog + Spec checkboxes + commit | reviewer | The agent side of the two-gate model |
| Gate | Name | Git hooks / inbox / Spec | System | commit / merge / evidence / decision / done |

The work item is the join key; every other object hangs off it:

```
K<n>
 ├─ primary doc ──> docs/... ──(document event)──> .osp/docs/index.jsonl
 ├─ decision tickets ──> .osp/inbox.jsonl
 ├─ tasks ────> Orca dispatch ──> .osp/roles/<id>/worklog.jsonl
 ├─ links ────> blocked_by / informed_by (other K)
 └─ attention ──> slot / budget / used
```

Roles are not part of the object model—they are executors, not work state; see [04 Execution Protocol and Orca Mapping](04-execution-and-orca.md).

## Two Families of Work Items

| Family | Type | Primary document | Human role |
|---|---|---|---|
| Decision | Architecture | ADR + TRD | owner + acceptor |
| Decision | Algorithm | Algorithm Note (protocol + conclusion) | owner + acceptor |
| Delivery/evidence | Feature | Spec | requirement owner + acceptor |
| Delivery/evidence | Bug | Bug Spec from `templates/bug-spec.md` (`.osp/plan.md` for T-small) | problem reporter + acceptor |
| Delivery/evidence | Experiment | Spec (pre-registration + results) | metric definer + verdict acceptor |

There are only two link types:

- `blocked_by`: hard dependency, the default for one-way-door decisions; execution cannot start until it is closed.
- `informed_by`: soft dependency; allows starting with a provisional decision.

## Work Item Fields

Fields live in two places, avoiding a third index:

1. **Kanban row**: `id / task / type / status / primary_doc / updated / note / parent`.
2. **Primary document front-matter**: `id / type / work_item / status / supersedes / owner / created`.

A Bug T-small without a durable primary document keeps its fields in the
metadata block of `.osp/plan.md`; a Feature T-small always has a small Spec.

Logical fields:

| Field | Meaning |
|---|---|
| `type` | feature / bug / experiment / architecture / algorithm |
| `family` | decision / delivery (derived from type; not stored separately) |
| `size` | T-small / T-medium / T-large |
| `severity` | Bug only: P0 / P1 / P2; drives urgency and interruption, not ceremony |
| `stage` | intake / framing / specify / dispatch / execute / review / accept / writeback / close |
| `account_owner` | always the AM |
| `stage_owner` | the role responsible for the current stage; at most one |
| `links` | `blocked_by` / `informed_by` |
| `parent` | parent `K<n>` for a child work item (Feature, Bug, Experiment); empty for a top-level item |
| `attention` | `budget` / `used` / `slot_state` |
| `session_refs` | Orca run / dispatch / chat id list |

## Invariants

1. A work item has exactly one id, one type, one family, one account owner (AM), and at most one stage owner.
2. Every durable document has front-matter: `id / type / work_item / status / supersedes`. This is the precondition for rebuilding `.osp/docs/index.jsonl`.
3. Every non-automatically-resolved ticket has `reversibility` and `default_action`; tickets are append-only, never deleted, only `withdrawn` or `superseded`.
4. Every execution task must leave a dispatch id in the worklog so the log can locate the session.
5. A work item is done = reviewer evidence gate + human acceptance gate; the AM may sign neither. Feature-route exception: when review is skipped for a reversible change, the AM signs the evidence gate; one-way doors and T-large never skip review (ADR 2026-12-02-feature-route-structure).
6. `.osp/docs/index.jsonl` is a derived cache; `kanban + docs + worklog` are the truth.

## Two Implementation Consequences

- **Work item metadata lives in the primary document's front-matter, not a third index.** Feature/Bug/Experiment use the Spec; Architecture uses ADR/TRD; Algorithm uses the Algorithm Note. A Feature T-small also uses a small Spec; a Bug T-small may keep its fields in the `.osp/plan.md` metadata block. T-medium/T-large Bugs use the Bug Spec variant (`templates/bug-spec.md`). An Experiment Spec adds `mode`, `frozen_at`, and `protocol_source`; it remains `type: spec`.
- **The kanban `primary_doc` field means "primary document"**, which may be a Spec, ADR, or Algorithm Note. The done gate must be type-aware, not a checkbox count.
