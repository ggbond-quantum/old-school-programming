---
name: osp-implement-spec
description: 'Implement a Spec as a task graph: build the blocked_by frontier, run bounded implementer subagents, merge their work, and stop at built/review. Use when a Spec has multiple tickets or independent slices, including a behavior-preserving refactor with expand-contract tickets. Not for a single-Spec change, architecture design, or accepting the result.'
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
| L1 (Orca) | `osp-dispatch` creates a worktree per ticket based on the work-item branch; implementers may run in parallel | `osp-merge` integrates each ticket into the work-item branch, never into `main` |

- No parallel writes in one workspace.
- A child Spec (`parent: K<n>`) never uses this L1 path; parent-branch mode
  overrides with sequential commits on the parent branch and no worktree.
- Only the work-item branch merges to `main`, once at close.
- No subagent capability: degrade to the main engineer; the gates stay the
  same and the run records `no subagent capability`.
- The main engineer owns the board, commit requests, and worklog; subagents do
  not write them.

## Parent-branch mode

When the Spec or plan carries `parent: K<n>`, this is a child of a T-large
parent:

- Resolve the parent Spec and the parent branch (`feat/K<n>-<slug>`,
  `fix/K<n>-<slug>`, or `mvp/K<n>-<slug>`). If either is missing, stop and ask
  the AM; do not invent a branch.
- Commit each ticket on the parent branch in sequence. Do not create a child
  branch, a worktree, or a per-child merge.
- After each ticket or child, run the parent's verification: the Bug baseline
  `verify` for a Bug parent, or the project's documented verification for a
  Feature parent. A child that breaks it is not done.
- Record the child commit range in the child Spec/plan and the parent child
  index; return the parent to `review`. Never set `done`, merge, or push.

## Refactor mode

When the board row's type is `refactor`, the tickets are expand, migrate, and
contract batches:

- There is no RED for new behavior. Verify the `## Behavior baseline` before
  and after each ticket.
- A ticket is structure-only: no public behavior change, no defect fix, no new
  dependency.
- Tests may move to the new seam, but public-behavior assertions must not
  change. If an assertion must change, stop and re-triage to Feature.
- Every ticket keeps the baseline green; a ticket that breaks it is not done.
- All tickets run on the one parent branch; there are no child Ks and no
  per-ticket merge.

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
2. Implement with `osp-tdd`: red, green, one vertical slice at a time. In
   refactor mode, use the behavior baseline instead of red/green and keep the
   diff structure-only.
3. Run typecheck and the ticket's tests; run the full suite when the ticket
   touches shared behavior.
4. Open a commit request; the engineer approves and commits.
5. Review the ticket diff with an independent review subagent when available.
6. Refresh the ticket onto the current work-item branch head and re-run the
   ticket verification. Then merge into the work-item branch (`osp-merge` in L1
   with `--main <work-item-branch>`; the engineer in L0). One ticket merge at a
   time. A ticket never merges to `main`. When the Spec is a child
   (`parent: K<n>`), use the T-large parent branch; do not create a child branch
   or a per-child merge.
7. Recompute the frontier; repeat until no tickets remain.
8. Run `/osp-code-review` on the integrated branch; fix in-change issues in a
   single implementer pass.
9. Stop at board `review` / plan `built`; do not mark `done`, do not push.

## Failure and stop rules

- Blocked ticket: record the blocking reason and keep it out of the frontier.
- Stale base: if the work-item branch moved, refresh the ticket and re-run its
  verification; do not merge on a stale first pass.
- Intent gap: stop and return to the Spec; do not guess.
- Failing verification: report the failing output and cause; no workaround.
- Review does not converge after five loops: stop and escalate.
- Pre-existing bug outside the change: defer to the board; do not fix it here.
- No self-selected backlog and no work outside the Spec.

## Boundaries

- No `done`, no push, no merge to `main`; acceptance is a separate gate.
- No child branch or per-child merge when `parent: K<n>` is present.
- No behavior change in refactor mode; re-triage to `osp-feature`.
- No architecture or product decisions; return to the Spec or the architect.
- No unbounded subagent briefs and no duplicated context.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.

## Done and evidence

- Every ticket is done or explicitly blocked with a reason.
- The frontier is empty or fully explained.
- The integrated branch passed the full suite and the review loop.
- In parent-branch mode, the parent verification passed and the child commit
  range is recorded.
- The board is `review` / plan is `built`; no criterion is marked done.
- Evidence: ticket states, commit hashes, test counts, review findings, deferred
  items, and the frontier history.
