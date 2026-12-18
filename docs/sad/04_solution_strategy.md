---
type: sad
version: 0.7.1
applies_to: 0.7.1
---

# 04 Solution Strategy

> Up: [index.md](index.md) · Previous: [03 Context and scope](03_context_and_scope.md) · Next: [05 Building block view](05_building_block_view.md)

The design is a small set of ideas applied consistently. If a proposal fights
one of these ideas, it needs an ADR, not a local exception.

## Strategy map

```mermaid
flowchart TB
    S1[Files are truth] --> S2[Work item is the unit of continuity]
    S2 --> S3[Attention is scheduled]
    S3 --> S4[Two-gate model + three gate groups]
    S4 --> S5[TDD and evidence]
    S5 --> S6[Role packages and self-contained briefs]
    S6 --> S7[Orca triggers, files write back]
    S7 --> S8[Local branch merge gate]
    S8 --> S9[Living SAD + ADR decision log]
    S9 --> S10[Deterministic stdlib tooling]
```

## S1 — Files are the truth

The durable sources are `docs/**`, `roles/**`,
`.osp/roles/*/worklog.jsonl`, and `.osp/kanban.md`. The docs index, `state.md`,
`plan.md`, the attention ledger, and Orca history are queues or derived views.
On conflict, the higher layer wins; derived files are rebuilt rather than
argued with. See [views/data-and-state.md](views/data-and-state.md).

## S2 — The work item is the unit of continuity

Every request becomes a work item `K<n>` with a type, a family, a size, links,
and a primary document. Work-item metadata lives in the board row plus the
primary document's front-matter; there is no third index. A new session reads
the board, the primary documents, and recent worklogs, not old chat.

## S3 — Attention is scheduled, not requested

Only a **decision ticket** may consume human attention. The route lead owns
"when", specialists own "what", the human owns "what is decided". Three global slots,
checkpoints, and touch budgets bound the cost. Reversible work proceeds on
silence; irreversible work blocks. See [06 Runtime view](06_runtime_view.md).

## S4 — Two-gate model, three gate groups

- **Definition gates** get the work right: intake, framing, readiness.
- **Execution gates** make the work safe: commit gate, merge gate.
- **Completion gates** prove the work: acceptance (reviewer evidence + human
  value), write-back, done.

The reviewer owns evidence; the human owns value; the route lead may sign
neither. This is the core invariant behind every lifecycle.

## S5 — TDD and evidence for delivery work

Feature, Bug, and Experiment work uses RED → GREEN. A refactor uses a behavior
baseline instead: the full suite and the public-behavior tests stay green before
and after, and there is no new-behavior RED. RED must precede
implementation and its output is evidence. For an Experiment, TDD targets the
**instrument**, not the hypothesis: a rejected hypothesis is still a successful
experiment; an untrustworthy instrument is the failure. The workflow requires
the `osp-build` execution discipline rather than defining a second TDD spec.

## S6 — Role packages and self-contained briefs

A role is a persona-only package (`roles/<id>/SOUL.md`), not an
agent identity. `SOUL.md` carries the persona and the `## Skills` table;
operating procedures live in `skills/osp-*/SKILL.md`. Before dispatch, the
dispatching lead assembles the role persona,
the work-item context, and a task brief that the worker can execute without
reading the whole repository or asking the human. A delivery worker may `ask`
only its lead (the PM, or the router for the item branch); it never talks to the
human directly.

## S7 — Orca triggers; files write back

Option C: the work item is the centre, files are state, and Orca is the trigger.
`worker-start`, `worker-done`, `ask`, `escalation`, merge, and document changes
are written back to the worklog, Spec checkboxes, board, or inbox. A crashed
route lead rebuilds from files; Orca history never becomes truth.

## S8 — Local branch merge gate

The worker lead signals done after the commit gate. The router first-passes the
branch diff (scope, files, evidence, conflicts, local checks), opens a mandatory
merge ticket, and merges only after human approval. No auto-merge and no
PR-hosted merge path.

## S9 — Living SAD plus an ADR decision log

The SAD is the current top-level architecture truth; ADRs hold decisions; a
change-level TRD states the technical requirements for one change; a Spec holds
acceptance. On conflict, the latest accepted decision wins; SAD prose alone is
not a decision. The SAD is updated at write-back and version-checked at release.

## S10 — Deterministic standard-library tooling

Scripts are small, testable, and stdlib-only. The docs index is deterministic;
the board, attention, merge, watchdog, package, and SAD checks are
non-interactive. Git hooks are the enforcement point; the watchdog is a duty,
not a daemon. An external runner may invoke `osp_watchdog.py check --json
--strict`; the script never self-schedules. This keeps OSP usable with no server
and no third-party runtime.

## What the strategy deliberately rejects

- A server or database as the source of truth (truth would move away from Git).
- A dashboard as the primary interface (watching it is an attention cost).
- A second TDD specification (the existing execution skill is the contract).
- Project-level TRDs as competing architecture authorities (the SAD replaces
  them; TRDs become per-change technical requirements).
- Auto-merge or silence-as-consent for irreversible work.
