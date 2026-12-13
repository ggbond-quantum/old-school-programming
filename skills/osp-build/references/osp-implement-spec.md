---
name: osp-implement-spec
description: 'Implement a Spec as a task graph: build the blocked_by frontier, run bounded implementer subagents, report their files and evidence to the worker lead, and stop at built/review. Use when a Spec has multiple tickets or independent slices, including a behavior-preserving refactor with expand-contract tickets. Not for a single-Spec change, architecture design, or accepting the result.'
---

# OSP Implement Spec

## Overview

A Spec with tickets is not a list of steps. The tickets form a **task graph**
with blocking relationships; at any time there is a **frontier** of ready
tickets. This skill drives that graph to a reviewed `built` state without taking
over the review, commit, merge, or acceptance gates.

`osp-build` remains the entry for one Spec or one change. This skill handles a
Spec split into tickets and can call `osp-build` per ticket or use bounded
implementer subagents.

## Inputs

- The active Spec and its tickets, with `blocked_by` edges.
- `docs/sad/05_building_block_view.md`, `08_crosscutting_concepts.md`, the
  change TRD when present, ADRs in the area, and `docs/CONTEXT.md` if it exists.
- The board row, `.osp/plan.md`, and `.osp/capabilities.md`.

## Task graph and frontier

1. Read the Spec and tickets; build the `blocked_by` graph.
2. The frontier is every ticket whose blockers are done; order it by risk,
   dependency, and the smallest runnable slice.
3. After each ticket, recompute the frontier; only then start newly ready
   tickets. Never pick work outside the graph or the Spec.

## Context pointers

Communication to and from subagents is sparse. Carry pointers, not duplicated
context: the Spec, ticket, research note, plan, previous commit. If a pointer can
carry it, do not paste it.

## Execution model

| Context | Implementers | Integration |
|---|---|---|
| L0, subagents available | Sequential bounded implementer subagents; one writer per workspace | The worker lead integrates the batch; one writer at a time |
| L0, no subagents | Main engineer implements sequentially | The worker lead commits the post-review batch |
| L1 (Orca) | The item's one worktree; tickets run sequentially in it | No per-ticket merge; the worker lead commits the post-review batch on the item branch |

- No parallel writes in one workspace; only the work-item branch merges to
  `main`, once at close.
- A child Spec (`parent: K<n>`) never uses this L1 path; parent-branch mode
  overrides with the worker lead's post-review batch on the parent branch and no
  worktree.
- No subagent capability: degrade to the main engineer; the gates stay the same
  and the run records `no subagent capability`.
- The worker lead owns the board, commit requests, and the batch; the engineer
  reports files and evidence and appends its own worklog.

## Parent-branch mode

When the Spec or plan carries `parent: K<n>`, this is a child of a T-large
parent; the shared rules are owned by `osp-build` ("Parent-branch mode").
Ticket deltas:

- All tickets land on the one parent branch (`feat/K<n>-<slug>`,
  `fix/K<n>-<slug>`, or `mvp/K<n>-<slug>`); no per-child merge and no per-ticket
  worktree.
- Run the parent verification after each ticket; report files and evidence, and
  let the worker lead commit the post-review batch and return the parent to
  `review`.

## Refactor lane mode

In the T-large Feature/Bug refactor lane, the lane rules are owned by `osp-build`
("Refactor lane mode"). Ticket deltas: the tickets are expand -> migrate ->
contract batches on the one parent branch (no child Ks, one integration branch);
run the baseline verification after each ticket and return the parent to
`review` after the last batch.

## Implementer brief

Every implementer gets a bounded brief: the ticket and Spec; files to read and
files it may change; acceptance criteria and required evidence; the pre-agreed
seams for TDD; forbidden actions (no new dependencies, no out-of-scope
refactors, no other tickets, no commits); report files and evidence to the
worker lead.

## Per-ticket loop

1. Pick a frontier ticket; confirm its brief and seams.
2. Implement with the `osp-build` TDD loop (`references/osp-tdd.md`), one
   vertical slice at a time; in refactor lane mode, use the behavior baseline.
3. Run typecheck and the ticket's tests; run the full suite when the ticket
   touches shared behavior.
4. Report the ticket's files and evidence to the worker lead; the lead writes
   the commit request after review and executes the batch.
5. Review the ticket diff with an independent review subagent when available.
6. Keep the ticket in the item's one worktree and re-run its verification. No
   per-ticket merge exists; the item branch is the only integration branch.
   Parent-branch mode applies when the Spec is a child.
7. Recompute the frontier; repeat until no tickets remain.
8. Run `/osp-code-review` on the item worktree; fix in-change issues in a single
   implementer pass.
9. Report ticket states and evidence; close-out (board `review` / plan `built`)
   follows `osp-build`.

## Failure and stop rules

- Blocked ticket: record the reason and keep it out of the frontier.
- Stale base: refresh the worktree and re-run the ticket verification before
  reporting; there is no per-ticket merge.
- Intent gap: stop and return to the Spec; do not guess.
- Failing verification: report the failing output and cause; no workaround.
- Shared failure rules (review loops, pre-existing bugs, step size) are owned by
  `osp-build` and `references/execution-discipline.md`. No self-selected backlog
  and no work outside the Spec.

## Boundaries

- No `done`, no push, no merge to `main`; acceptance is a separate gate.
- No architecture or product decisions; return to the Spec or the architect.
- No unbounded subagent briefs and no duplicated context.

## Done and evidence

- Every ticket is done or explicitly blocked with a reason; the frontier is
  empty or fully explained.
- The item worktree passed the full suite and the review loop.
- In parent-branch mode, the parent verification passed and the worker lead
  records the batch commit range.
- The worker lead sets the board to `review` / the plan to `built`; no criterion
  is marked done.
- Evidence: ticket states, batch commit hashes, test counts, review findings,
  deferred items, and the frontier history.
