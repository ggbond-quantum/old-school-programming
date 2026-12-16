---
name: osp-tickets
description: '[Process & team] Decide whether and how to decompose a work item into slices or behavior tickets before implementation; owns slice validity, coverage, ordering, and the slice session model. Not for ticket execution, sizing, or dispatch mechanics.'
---

# OSP Tickets

## Trigger

- The PM (worker lead) runs it before the implement dispatch: feature-agile
  T-medium (after document convergence: slice into child Specs or keep one
  handoff); the behavior stage of feature-refactor / bug-refactor after
  structural batches (behavior tickets in the parent Spec); mvp-greenfield
  stage 8 decomposition (slice validity; the route keeps the child caps).
- Not for ticket-graph execution (the `osp-build` implement-spec recipe), size
  grading (`osp-triage`), TDD and route sizing (`osp-build`), or dispatch
  mechanics (`../osp-workflow/dispatch.md`).

## Procedure

1. Own the decomposition decision only: whether to slice, how to slice, and
   whether each slice is valid. It never implements, dispatches, or re-grades
   size. Decision record:
   [ADR 2026-12-16](../../../docs/adr/2026-12-16-osp-tickets-decomposition-skill.md).
2. Decomposition triggers:
   - **T-medium Feature:** slice when the acceptance criteria cluster into two
     or more independently verifiable behaviors, OR the work exceeds one fresh
     builder context. Output: sequential child Specs through the feature-agile
     "Child delivery" section (`parent: K<n>`, parent-branch mode); each child
     gets its own implement stage and engineer handoff. Neither trigger holds:
     record "no slice" and dispatch one handoff.
   - **T-large Feature/Bug refactor:** when criteria cluster independently,
     plan multiple behavior tickets inside the parent Spec; each ticket runs
     its own RED/GREEN and the baseline stays green after every batch. A
     single-root-cause Bug fix stays one batch. No child Ks; one parent branch
     and one merge.
   - **MVP stage 12:** osp-tickets owns slice validity; the route keeps the
     caps (1 foundation + 2-5 vertical-slice children, <=6 total).
3. A slice is valid only when all hold: (1) a narrow complete path through all
   layers, not a horizontal layer; (2) independently demoable/verifiable, with
   its own acceptance criteria and its own verification command; (3) fits one
   fresh builder context; (4) Prefactor work runs first when a slice needs it;
   (5) dependencies between slices are explicit `blocked_by` edges.
4. Wide-refactor exception: structural work never slices into vertical behavior
   slices. It slices as expand -> migrate batches -> contract, with the
   baseline/CI green after every batch. Behavior tickets land after the
   structural batches, per the T-large lane gates in
   `../osp-feature/routes/feature-refactor.md` and
   `../osp-bug/routes/bug-refactor.md`.
5. Coverage and ordering: every parent acceptance criterion, ADR rule, and SAD
   view requirement is covered by a slice or explicitly deferred with an
   owner. No orphan slice: each maps to at least one parent requirement. Order
   by dependency first, then risk, then value.
6. Outputs: child Spec skeletons (T-medium, MVP) or a behavior-ticket list in
   the parent Spec (T-large); a decomposition record in `.osp/plan.md`: the
   trigger that fired (or "no slice"), the slice list, the ordering rationale.
   Each skeleton carries: title, type, size, `parent: K<n>`, `covers` (parent
   criterion / ADR / SAD view IDs), `verify` (observable evidence),
   `blocked_by`, the parent branch, and an acceptance theme.
7. Child Spec skeleton files: a skeleton is a draft-state Spec file, not a new
   artifact type: `type: spec` with `status: draft`, created from the Spec
   template (`../../templates/spec/spec.md`); the template owns the field list.
   - Placement: flat `docs/specs/`, the same directory as every Spec. No
     per-parent subdirectory and no skeleton body inside the parent Spec; the
     parent keeps a `## Child index` link table; the record stays in
     `.osp/plan.md`.
   - Naming: the canonical `<yyyy-mm-dd>-<slug>.md` per the doc-system contract
     (`../osp-workflow/doc-system.md`). Parentage lives in front-matter, never
     in the filename.
   - Front-matter: `work_item: K<parent>` (a slice never gets its own K) plus
     `parent: K<parent>` for the Child index back-link, and the skeleton keys
     `size`, `covers`, `verify`, `blocked_by`, `parent_branch`.
   - Lifecycle: `status: draft` until the PM completes it into an executable
     Spec through `osp-spec` (`../osp-spec/SKILL.md`), before that slice's
     implement dispatch; it freezes at acceptance like every Spec.
8. Session model (T-medium, T-large, and MVP alike): a slice is a ticket or
   child Spec within one item; it never gets its own K number, branch, or
   worktree. One slice = one session: each engineer handoff opens a fresh
   window (`--chat new`) in the item worktree on the parent branch.
   Slices run sequentially; one writer per worktree; the parent's verification
   runs after each slice, and the parent merges once at close. Ordered batches
   (expand -> migrate -> contract) change the order, not this dispatch shape.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Document-system rules for child Spec naming and front-matter: `../osp-workflow/doc-system.md`.
- Child delivery: `../osp-feature/routes/feature-agile.md`.
- Size rubric: `../osp-triage/triage.md`.
- The decomposition decision is recorded in `.osp/plan.md` before the implement
  dispatch.

## Stop

- Stop at the decomposition decision: no implementation, no dispatch
  execution, no size re-grade. No new client gate: existing framing/decision
  tickets carry any client question the decision surfaces.
- Never self-accept.