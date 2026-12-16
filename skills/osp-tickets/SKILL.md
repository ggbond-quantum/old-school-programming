---
name: osp-tickets
description: '[Process & team] Decide whether and how to decompose a work item into slices or behavior tickets before implementation; owns slice validity, coverage, ordering, and the slice session model. Not for ticket execution, sizing, or dispatch mechanics.'
---

# OSP Tickets

Decide whether and how to decompose a work item into slices or behavior tickets before implementation; owns slice validity, coverage, ordering, and the slice session model.

## Trigger

- The PM (worker lead) runs it before the implement dispatch: feature-agile
  T-medium (after document convergence, before implement: slice into child
  Specs or keep one handoff); the behavior stage of feature-refactor /
  bug-refactor, after structural batches (one or more behavior tickets in the
  parent Spec); and mvp-greenfield stage 8 decomposition (slice validity; the
  route keeps the child caps).
- Not for ticket-graph execution (the `osp-build` implement-spec recipe), size grading
  (`osp-triage`), TDD and route sizing (`osp-build`), or dispatch mechanics
  (the shared dispatch contract, `../osp-workflow/dispatch.md`).

## Procedure

1. Own the decomposition decision only: whether to slice a work item, how to
   slice it, and whether each slice is valid. This skill decides; it never
   implements, dispatches, or re-grades size. Decision record:
   [ADR 2026-12-16](../../../docs/adr/2026-12-16-osp-tickets-decomposition-skill.md).
   Ownership boundaries: osp-tickets owns decomposition triggers, slice
   validity, the wide-refactor exception, coverage, skeleton fields, and slice
   ordering; ticket-graph execution stays in the `osp-build` implement-spec
   recipe (`../osp-build/references/implement-spec.md`); TDD, route sizing, and
   the parent-branch execution steps stay in `osp-build`; the slice session
   model is owned here (step 8); size rubrics and MVP child caps stay in
   `osp-triage` and the MVP route; dispatch mechanics stay in the shared
   dispatch contract (`../osp-workflow/dispatch.md`).
2. Apply the decomposition triggers:
   - **T-medium Feature:** slice when the acceptance criteria cluster into two
     or more independently verifiable behaviors, OR the work exceeds one fresh
     builder context. Output: sequential child Specs through the feature-agile
     "Child delivery" section (`parent: K<n>`, parent-branch mode); each child
     is its own delivery unit with its own implement stage and engineer
     handoff. When neither trigger holds, record "no slice" and dispatch one
     handoff.
   - **T-large Feature/Bug refactor:** when criteria cluster independently, plan
     multiple behavior tickets inside the parent Spec; each ticket runs its own
     RED/GREEN and the baseline stays green after every batch. A
     single-root-cause Bug fix stays one batch. "No child Ks", one parent
     branch, and one merge are unchanged.
   - **MVP stage 12:** osp-tickets owns slice validity; the route keeps the
     caps (1 foundation + 2-5 vertical-slice children, <=6 total).
3. Validate each slice; it is valid only when all hold: (1) it is a narrow
   complete path through all layers, not a horizontal layer; (2) it is
   independently demoable/verifiable, with its own acceptance criteria and its
   own verification command; (3) it fits one fresh builder context;
   (4) Prefactor work runs first when a slice needs it; (5) dependencies
   between slices are explicit `blocked_by` edges.
4. Wide-refactor exception: structural work never slices into vertical behavior
   slices. It slices as expand -> migrate batches -> contract, with the
   baseline/CI green after every batch. Behavior tickets land after the
   structural batches, per the T-large lane gates in
   `../osp-feature/routes/feature-refactor.md` and
   `../osp-bug/routes/bug-refactor.md`.
5. Coverage check and ordering: every parent acceptance criterion, ADR rule, and
   SAD view requirement is covered by a slice or explicitly deferred with an
   owner. No orphan slice: each slice maps to at least one parent requirement.
   Order slices by dependency first, then risk, then value.
6. Produce outputs: child Spec skeletons (T-medium, MVP) or a behavior-ticket
   list in the parent Spec (T-large), with `blocked_by` edges and per-slice
   acceptance criteria plus verification; a decomposition record in
   `.osp/plan.md`: the trigger that fired (or "no slice"), the slice list, and
   the ordering rationale. Each child Spec skeleton carries: title, type, size,
   `parent: K<n>`, `covers` (parent criterion / ADR / SAD view IDs), `verify`
   (observable evidence), `blocked_by`, the parent branch, and an acceptance
   theme.
7. Child Spec skeleton files: a skeleton is a draft-state Spec file, not a new
   artifact type: `type: spec` with `status: draft`, created from the Spec
   template (`../../templates/spec/spec.md`); the template owns the field list.
   - Placement: flat `docs/specs/`, the same directory as every Spec. No
     per-parent subdirectory and no skeleton body inside the parent Spec; the
     parent Spec keeps a `## Child index` link table, and the decomposition
     record stays in `.osp/plan.md`.
   - Naming: the canonical `<yyyy-mm-dd>-<slug>.md` per the doc-system contract
     (`../osp-workflow/doc-system.md`); the slug describes the slice's
     behavior. Parentage lives in front-matter, never in the filename.
   - Front-matter: `work_item: K<parent>` (a slice never gets its own K) plus
     `parent: K<parent>` for index grouping and the Child index back-link, and
     the skeleton keys `size`, `covers`, `verify`, `blocked_by`, `parent_branch`.
   - Lifecycle: the skeleton stays `status: draft` until the PM completes it
     into an executable Spec through `osp-spec` (`../osp-spec/SKILL.md`), before
     that slice's implement dispatch; it freezes at acceptance like every Spec.
8. Session model (T-medium, T-large, and MVP alike): a slice is a ticket or
   child Spec within one item; it never gets its own K number, branch, or
   worktree. One slice = one session: each slice's engineer handoff opens its
   own fresh window (`--chat new`) in the item worktree on the parent branch.
   Slices run sequentially; one writer per worktree; the parent's verification
   runs after each slice, and the parent merges once at close. Ordered batches
   (expand -> migrate -> contract) change the order, not this dispatch shape.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Document-system rules for child Spec naming and front-matter: `../osp-workflow/doc-system.md`.
- Child delivery: `../osp-feature/routes/feature-agile.md`.
- Size rubric: `../osp-triage/triage.md`.
- The decomposition decision is recorded in `.osp/plan.md` before the implement
  dispatch; no new client gate is opened.
- Outputs: child Spec skeletons (T-medium, MVP) or a behavior-ticket list; the
  `.osp/plan.md` decomposition record with the trigger that fired, the slice
  list, and the ordering rationale.

## Stop

- Stop at the decomposition decision: no implementation, no dispatch execution,
  no size re-grade. Implementation belongs to `osp-build` (including its
  implement-spec recipe); dispatch execution belongs to the shared dispatch
  contract (`../osp-workflow/dispatch.md`); size re-grade belongs to
  `osp-triage`.
- No new client gate: existing framing/decision tickets carry any client
  question the decision surfaces.
- Never self-accept.
