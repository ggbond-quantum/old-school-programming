---
id: trd-super-agent-workflow-06-failure-handling-and-watchdog
type: trd
work_item: K37
status: draft
supersedes: null
owner: architect
created: 2026-12-02
---

# 06 Failure Handling and Watchdog

> Up: [index.md](index.md) · Previous: [05 State Layout and File Contracts](05-state-layout-and-file-contracts.md) · Next: [07 Metrics, Rollout, and Out of Scope](07-metrics-rollout-and-out-of-scope.md)

## Failure Classes and First Response

| Class | Failure | First response | Owner |
|---|---|---|---|
| Attention | Human silence past deadline | Two-way items execute the default; one-way items stay blocked | AM |
| Attention | Ambiguous answer | Open a clarification ticket; do not guess | AM / requesting specialist |
| Attention | Slot overflow | Park the lowest-priority item with a wake condition | AM |
| Attention | Attention queue > 6 | Stop dispatching; clear the queue | AM |
| Execution | Worker stalled | `worker-show` → `send` a nudge → stop or retry | AM |
| Execution | Worker lost / exited | Distinguish first; silence is not proof of exit | AM |
| Execution | Out-of-scope changes | Commit gate rejects; reviewer blocks; AM rejects the branch | gate / reviewer / AM |
| Execution | Self-acceptance or gate bypass | Hard block; open a risk ticket; human decides | AM |
| Execution | Role overreach | Refuse dispatch or commit; retrospective | AM |
| State | Docs index drift | Rebuild the index | AM |
| State | Kanban/primary-document mismatch | The document wins; update the kanban | AM |
| State | Missing front-matter | Mark legacy or backfill | Producing specialist |
| State | Orphan work item | Park or close with a reason | AM |
| State | Circular `blocked_by` | Reject the link; human adjudicates | AM |
| Infrastructure | Orca unavailable | Degrade to single-host; record; reconcile on return | AM |
| Infrastructure | AM crash | New AM recovers from files | New AM |
| Infrastructure | Gate offline | P0; no merges until restored | AM |
| Infrastructure | Global ledger unwritable | Project-local ledger + warning | AM |
| Infrastructure | Hook failure | Read `.osp/hook-errors.log`; repair | AM |

## Watchdog: Duties, Checks, Cadence

The watchdog is **not a new role and not a background daemon**; it is a duty of the AM. It runs:

- before every dispatch (light check);
- at every checkpoint (full check);
- on optional Orca automation ticks (30–60 minutes);
- on SessionStart and human interaction in single-host mode.

Full checklist:

1. **Gate health**: `.git/hooks` installed and executable; no new errors in `.osp/hook-errors.log`.
2. **Mainline health**: CI / build status; a red mainline is P0 immediately.
3. **Gate bypass audit**: compare `git log` with `.osp/commit-history/`; any unmatched commit is P0.
4. **Worker health**: running, stalled, lost; tasks with no progress for too long.
5. **Work item health**: `doing` with no worklog for N days; orphan items; circular dependencies.
6. **Attention health**: expired tickets, queue depth, slot consistency with the global ledger, acceptance queue.
7. **State health**: docs index staleness; documents missing front-matter; kanban/primary-document status conflicts.

Output goes into the `health` block of `.osp/state.md`; no separate report file. Deterministic repairs (rebuild the index, release orphan slots) are done and recorded; non-deterministic repairs (overreach, gate bypass) must open a ticket.

## Key Failure Sequences

### AM crash / restart

1. Read `state.md`, `kanban.md`, `inbox.jsonl`, recent worklogs, the global attention ledger.
2. Rebuild slots: count items in human-facing stages, reconcile with the ledger, release orphan reservations.
3. Verify gates and any Orca workers still running.
4. Present a "resumed" digest: what is in flight, what is stuck, what the human must do.
5. Depend on no old chat history.

### Orca unavailable

1. Mark `L0` in `state.md`.
2. Stop new dispatches; move in-flight tasks to sequential execution.
3. Record the degradation in the worklog.
4. When Orca returns: list runs/workers, adopt or close orphans, correct `session_refs`, switch back to `L1`.

### Gate offline

1. Open a P0 ticket.
2. Stop merges; branch work may continue but is marked "not gated".
3. After restoration, re-run evidence checks on every commit made while offline, then allow merges.

### Gate bypass

1. Freeze the branch and open P0.
2. Compare commits with requests; re-run evidence checks.
3. Even if evidence is valid, record an exception; the human decides whether to accept.
4. Do not rewrite Git history unilaterally.
5. A repeat becomes a process change, not another patch.

### Worker stall

1. `worker-show` / `worker-read`.
2. `send` a specific question, not "are you okay".
3. Two checkpoints with no progress → stop and retry with a narrower brief, or split the task.
4. Two consecutive stalls on the same task → hand to the human; usually the brief is ambiguous.

### State drift

1. Rebuild the docs index.
2. Correct the kanban from the documents.
3. Re-derive slots from work items; release orphans.
4. Record the repair in `state.md`; never silently.

## Circuit Breakers

States: `normal → degraded (stop new dispatch, finish in-flight) → frozen (only P0 and human-initiated work)`.

Triggers:

- 2 gate bypasses in 7 days → freeze merges;
- 3 worker stalls on the same task → stop retrying; hand to the human;
- 2 acceptance rejections on the same item → return to framing, not execute;
- queue > 6 or a one-way ticket blocked for more than 48 hours → stop dispatching;
- gate offline for more than one checkpoint → freeze.

Leaving a circuit breaker requires a human ticket; the AM cannot self-recover from `frozen`.

## Failure Ownership and Learning

Each failure has exactly one owner: the AM owns state and scheduling, specialists own documents and decision quality, workers own code, reviewers own evidence, the human owns irreversible decisions and acceptance.

The same class of failure twice → must go to a retrospective, whose only outputs are:

- change a template (Spec / ADR / Algorithm Note / brief);
- change a skill (role SKILL or process skill);
- change a gate (hook / validation rule);
- change a role boundary (responsibility or layer).

Do not blame agents; fix the process artifact that produced the failure.
