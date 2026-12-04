---
name: osp-implement-spec
description: 'Implement a Spec as a task graph: build the blocked_by frontier, run bounded implementer subagents, merge their work, and stop at built/review. Use when a Spec has multiple tickets or independent slices. Not for a single-Spec change, architecture design, or accepting the result.'
---

# OSP Implement Spec

## Overview

A Spec with tickets is not a list of steps. The tickets form a **task graph**
with blocking relationships; at any time there is a **frontier** of tickets that
are ready. This skill drives that graph to a reviewed `built` state without
taking over the review, merge, or acceptance gates.

`osp-build` remains the entry for one Spec or one change. This skill is for a
Spec whose work is split into tickets, and it can call `osp-build` per ticket or
use bounded implementer subagents.

## Inputs

- The active Spec and its tickets, with `blocked_by` edges.
- `docs/sad/05_building_block_view.md` and `08_crosscutting_concepts.md`; the
  change TRD when present; ADRs in the area.
- `docs/CONTEXT.md` if it exists.
- The board row and `.osp/plan.md`.
- `.osp/capabilities.md` for subagent and worktree capability.

## Task graph and frontier

1. Read the Spec and tickets; build the `blocked_by` graph.
2. The frontier is every ticket whose blockers are done.
3. Order the frontier by risk, dependency, and the smallest runnable slice.
4. After each merge, recompute the frontier; only then start newly ready tickets.
5. Never pick work outside the graph or the Spec.

## Context pointers

Communication to and from subagents should be sparse. Carry pointers, not
duplicated context: the Spec, the ticket, the research note, the plan, the
previous commit. If a pointer can carry it, do not paste it.

## Execution model

| Context | Implementers | Integration |
|---|---|---|
| L0, subagents available | Sequential bounded implementer subagents; one writer per workspace | Main engineer applies/merges; one writer at a time |
| L0, no subagents | Main engineer implements sequentially | Main engineer |
| L1 (Orca) | `osp-dispatch` creates a worktree per ticket; implementers may run in parallel | `osp-merge` integrates |

- No parallel writes in one workspace.
- No subagent capability: degrade to the main engineer; the gates stay the
  same and the run records `no subagent capability`.
- The main engineer owns the board, commit requests, and worklog; subagents do
  not write them.

## Implementer brief

Every implementer gets a bounded brief:

- the ticket and the Spec;
- files to read and files it may change;
- acceptance criteria and the required evidence;
- the pre-agreed seams for TDD;
- forbidden actions: no new dependencies, no out-of-scope refactors, no other
  tickets, no commits outside the request protocol.

## Per-ticket loop

1. Pick a frontier ticket; confirm its brief and seams.
2. Implement with `osp-tdd`: red, green, one vertical slice at a time.
3. Run typecheck and the ticket's tests; run the full suite when the ticket
   touches shared behavior.
4. Open a commit request; the engineer approves and commits.
5. Review the ticket diff with an independent review subagent when available.
6. Merge into the parent branch (`osp-merge` in L1; the engineer in L0).
7. Recompute the frontier; repeat until no tickets remain.
8. Run `/osp-code-review` on the integrated branch; fix in-change issues in a
   single implementer pass.
9. Stop at board `review` / plan `built`; do not mark `done`, do not push.

## Failure and stop rules

- Blocked ticket: record the blocking reason and keep it out of the frontier.
- Intent gap: stop and return to the Spec; do not guess.
- Failing verification: report the failing output and cause; no workaround.
- Review does not converge after five loops: stop and escalate.
- Pre-existing bug outside the change: defer to the board; do not fix it here.
- No self-selected backlog and no work outside the Spec.

## Boundaries

- No `done`, no push, no merge to `main`; acceptance is a separate gate.
- No architecture or product decisions; return to the Spec or the architect.
- No unbounded subagent briefs and no duplicated context.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.

## Done and evidence

- Every ticket is done or explicitly blocked with a reason.
- The frontier is empty or fully explained.
- The integrated branch passed the full suite and the review loop.
- The board is `review` / plan is `built`; no criterion is marked done.
- Evidence: ticket states, commit hashes, test counts, review findings, deferred
  items, and the frontier history.
