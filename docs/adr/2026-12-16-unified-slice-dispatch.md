---
id: adr-2026-12-16-unified-slice-dispatch
type: adr
work_item: K140
status: accepted
supersedes: null
owner: am
created: 2026-12-16
---

# ADR: Unify slice dispatch on one session per slice in the parent worktree

- Date: 2026-12-16
- Status: accepted

## Context

A child Spec is an independent vertical slice of its parent work item, not a
work item of its own. The prose had drifted into three contradictory shapes:

- `skills/osp-workflow/dispatch.md` refused to dispatch any item with
  `parent: K<n>` and pointed at the implement-spec recipe instead, while
  `skills/osp-tickets/SKILL.md` already gave each slice its own fresh engineer
  window (`--chat new`).
- `skills/osp-workflow/delivery-git.md` and `skills/osp-build/SKILL.md`
  scoped parent-branch mode to MVP children (delivery-git) or to "a child of a
  T-large parent" (osp-build), although T-medium child Specs use the same
  shape; `skills/osp-build/references/implement-spec.md` even said a child
  Spec uses "no worktree", contradicting work in the parent worktree.
- The Bug refactor gates block omitted the known-defect-path exception that
  the Bug deltas and the shared lane table already carry.

The client ruled the old design over-complicated: slices are independent by
default, so their commits on the shared parent branch do not interfere, and
one dispatch rule suffices for every tier.

## Decision

One unified slice dispatch rule, owned by `osp-tickets` (session model step):

- A slice (behavior ticket or child Spec) never gets its own K, branch, or
  worktree. One slice = one session: each slice's engineer handoff opens a
  fresh window (`--chat new`) in the parent item's worktree on the parent
  branch.
- Slices run sequentially; one writer per worktree. The parent's verification
  runs after each slice. The parent merges once at close.
- The rule applies to T-medium, T-large, and MVP alike. T-large refactor
  batches (expand -> migrate -> contract) keep their ordered `blocked_by`
  dependencies; ordering changes the sequence, not the dispatch shape.

Single owner plus pointers: `dispatch.md` states slices are not separate work
items and points at the osp-tickets session model; `delivery-git.md`
generalizes parent-branch mode to any `parent: K<n>` child; `osp-build` and
its implement-spec recipe keep the execution steps (resolve the parent
branch, engineer does not commit, worker lead batch-commits, parent
verification, back to `review`) and point at osp-tickets for the session
model. The Bug refactor gates block gains the defect-path exception wording.

Two safeguards stay: serial single-writer execution and parent verification
after every slice.

## Plain-language summary (mandatory, ≤ 150 words)

A big task can be cut into vertical slices. Each slice is small enough for
one fresh engineer session, and all slices share the parent task's branch and
working directory. Because slices are independent, their commits do not
collide. The old rules described this three different ways and even forbade
dispatching slices at all. We now keep one rule in one place (osp-tickets):
one slice, one new session, same parent branch, work one at a time, check the
parent's verification after each slice, merge once when the parent closes.
Other files keep a one-line pointer. This works the same for medium, large,
and MVP tasks; large refactor batches keep their fixed order.

## Alternatives considered

- Keep per-tier dispatch rules (MVP-only parent-branch mode, T-large recipe
  only) — why not chosen: three shapes for one mechanism; the client ruled
  the design over-complicated.
- Give each slice its own branch/worktree — why not chosen: slices are
  independent commits on one branch by default; per-slice branches add merge
  overhead without a conflict to solve.
- Drop the serial single-writer and per-slice parent verification safeguards
  — why not chosen: they are the cheap insurance that keeps the shared branch
  green; the client kept them.

## Consequences

- Positive: one owner for the slice session model; dispatch, delivery-git,
  and osp-build agree; the implement-spec "no worktree" contradiction and the
  Bug gates exception drift are fixed.
- Negative / costs: prose edits across five skill files plus the
  implement-spec recipe; tests pinning the old tokens must stay green.
- Follow-ups: none; a future conflict between slices would re-open the
  per-slice branch question under the two-occurrence criterion.
