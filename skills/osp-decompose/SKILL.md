---
name: osp-decompose
description: '[Requirements & product] Turn an accepted PRD, ADR, change TRD, SAD view, or parent Spec into buildable work: epics and stories with checkable acceptance criteria and a sequenced kanban, or child Features/Bugs as vertical slices with parent links. Use when the user asks to create epics and stories or decompose a PRD/ADR/Spec into work. Not for implementation or pure refactor children.'
---

# OSP Decompose

## Purpose

Turn an accepted architecture decision and a parent Spec into child work items
with Spec skeletons, dependency order, and parent links. The parent is one
requirement; the children are the smallest independently verifiable slices.

## When / When not

Use after the client decision and before child delivery for Feature T-large,
Bug T-large, and MVP T-large.

Do not use for PRD-to-epic planning (`osp-create-epics-and-stories`), a single
child that is already small, or implementation.

## Inputs

- The parent Spec.
- The accepted ADR, change-level TRD, and SAD views.
- The PRD, UX, and `docs/CONTEXT.md`.
- The scan artifacts and the current board.

## Procedure

1. Build a requirement and decision inventory: every parent acceptance
   criterion, ADR invariant, SAD view requirement, NFR rule, and deferred item
   that needs work.
2. Slice vertically: one child is one user-value outcome or one defect
   containment slice, end-to-end verifiable in one session. Do not slice by
   layer or theme. Do not create a standalone setup, go-live, or pure refactor
   child; the one exception is the mandatory foundation child under an MVP
   parent (see below).
3. Enforce the child size cap: T-small or T-medium only. A child that needs
   T-large means the decomposition failed; return to architecture design and
   split again.
4. For each child, write the title, type (Feature or Bug), size,
   `parent: K<n>`, `covers` (parent criterion, ADR, or SAD view IDs), `verify`
   (observable evidence), dependencies (`blocked_by`/`after`), the parent
   branch, and an acceptance theme.
5. Write a child Spec skeleton for each T-medium child: goal, traces, `parent`,
   `covers`, `verify`, acceptance themes, dependencies, parent branch, and size.
   For a T-small child, create the board row and a `.osp/plan.md` placeholder;
   do not write a full executable Spec.
6. Run the coverage check: every parent criterion, ADR rule, and SAD view
   requirement is covered by a child or explicitly deferred with an owner. No
   orphan child.
7. Order by dependency, then risk, then value. Update the parent `## Child
   index` and the board `parent` column. Keep one parent branch.
8. Present the coverage matrix and the order to the worker lead. The client
   decision already happened; decomposition adds no client touch.

## MVP parent (greenfield)

When the parent row's type is `mvp`, add these constraints:

- Exactly one foundation child, created first. It delivers the repository
  scaffold, dependency manifest, a runnable test framework with one passing
  smoke test, lint/format, a reproducible local verify command, CI
  configuration, the root `VERSION` file, a hello-world entry point, and the
  README quickstart. It does not deliver product features, deployment, or
  monitoring.
- Two to five vertical-slice children after the foundation; six children in
  total at most.
- Every child is a Feature and T-small or T-medium; a T-large child means the
  decomposition failed.
- The parent Spec holds the MVP scope checklist and the integration criteria;
  one parent branch; one merge.

## Output shape

```markdown
## Child index

| Child | Type | Size | Covers | Verify | Depends on | Spec |
|---|---|---|---|---|---|---|
```

## Outputs

- Child K rows in `.osp/kanban.md` with `parent`.
- Child Spec skeletons under `docs/specs/`.
- The parent `## Child index`.
- The coverage matrix and the order.

## Gates

The decomposition gate: coverage complete, every child is T-small/T-medium,
every child has `parent`, one parent branch, and no pure refactor child. An MVP
parent additionally has exactly one foundation child first, at most six
children, and the foundation contract above.

## Failure and stop rules

- A T-large child returns to design.
- A missing parent criterion is an open question for the architect.
- A child with no observable outcome is split or merged.
- A child outside the parent's scope is a new work item, not a child.

## Done and evidence

Show the coverage matrix, child list with Spec paths, board diff, parent index,
and open gaps.

## Boundaries

- No implementation, new architecture decision, or full child Specs.
- No per-child branch and no pure refactor child.
- A standalone refactor uses one Refactor Spec with tickets; it is not
  decomposed into child Ks.
- No Handoff section; routing belongs to the role preflight and
  `.osp/capabilities.md`.

## Merged references (K103)

| Mode | Reference | Absorbed from |
|---|---|---|
| create-epics-and-stories | `references/osp-create-epics-and-stories.md` | `osp-create-epics-and-stories` |
