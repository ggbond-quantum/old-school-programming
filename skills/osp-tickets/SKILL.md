---
name: osp-tickets
description: '[Process & team] Decide whether and how to decompose a work item into slices or behavior tickets before implementation; owns slice validity, coverage, ordering, and the slice session model. Not for ticket execution, sizing, or dispatch mechanics.'
---

# OSP Tickets

## Trigger

- The PM (worker lead) runs it before the implement dispatch: feature-agile
  T-medium (after document convergence: slice into slice Specs or keep one
  handoff); the behavior stage of feature-refactor / bug-refactor after
  structural batches (behavior tickets in the item Spec); mvp-greenfield
  stage 8 decomposition (slice validity; the route keeps the slice caps).
- Not for ticket-graph execution (the `osp-build` implement-spec recipe), size
  grading (`osp-triage`), TDD and route sizing (`osp-build`), or dispatch
  mechanics (`../osp-dispatch/SKILL.md`).

## Procedure

1. Own the decomposition decision only: whether to slice, how to slice, and
   whether each slice is valid. It never implements, dispatches, or re-grades
   size. Decision record:
   [ADR 2026-12-16](../../../docs/adr/2026-12-16-osp-tickets-decomposition-skill.md).
2. Decomposition triggers:
   - **T-medium Feature:** slice when the acceptance criteria cluster into two
     or more independently verifiable behaviors, OR the work exceeds one fresh
     builder context. Output: sequential slice Specs through the feature-agile
     "Slice delivery" section (`slice_of: K<n>`, item-branch mode); each slice
     gets its own implement stage and engineer handoff. Neither trigger holds:
     record "no slice" and dispatch one handoff.
   - **T-large Feature/Bug refactor:** when criteria cluster independently,
     plan multiple behavior tickets inside the item Spec; each ticket runs
     its own RED/GREEN and the baseline stays green after every batch. A
     single-root-cause Bug fix stays one batch. No slice Ks; one item branch
     and one merge.
   - **MVP stage 12:** osp-tickets owns slice validity; the route keeps the
     caps (1 foundation slice + 2-5 vertical slices, <=6 total).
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
5. Coverage and ordering: every item acceptance criterion, ADR rule, and SAD
   view requirement is covered by a slice or explicitly deferred with an
   owner. No orphan slice: each maps to at least one item requirement. Order
   by dependency first, then risk, then value.
6. Outputs: slice Spec skeletons (T-medium, MVP) or a behavior-ticket list in
   the item Spec (T-large); a decomposition record in `.osp/plan.md`: the
   trigger that fired (or "no slice"), the slice list, the ordering rationale.
   Each skeleton carries: title, type, size, `slice_of: K<n>`, `covers` (item
   criterion / ADR / SAD view IDs), `verify` (observable evidence),
   `blocked_by`, the item branch, and an acceptance theme.
7. Slice Spec skeleton files: a skeleton is a draft-state Spec file, not a new
   artifact type: `type: spec` with `status: draft`, created from the Spec
   template (`../../templates/spec/spec.md`); the template owns the field list.
   - Placement: flat `docs/specs/`, the same directory as every Spec. No
     per-item subdirectory and no skeleton body inside the item Spec; the
     item Spec keeps a `## Slice index` link table; the record stays in
     `.osp/plan.md`.
   - Naming: the canonical `<yyyy-mm-dd>-<slug>.md` per the doc-system contract
     (`../osp-workflow/doc-system.md`). The slice-of relation lives in
     front-matter, never in the filename.
   - Front-matter: `work_item: K<n>` (a slice never gets its own K) plus
     `slice_of: K<n>` for the Slice index back-link, and the skeleton keys
     `size`, `covers`, `verify`, `blocked_by`, `item_branch`.
   - Lifecycle: `status: draft` until the PM completes it into an executable
     Spec through `osp-spec` (`../osp-spec/SKILL.md`), before that slice's
     implement dispatch; it freezes at acceptance like every Spec.
8. Session model (T-medium, T-large, and MVP alike): a slice is a ticket or
   slice Spec within one item; it never gets its own K number, branch, or
   worktree. One slice = one session: each engineer handoff opens a fresh
   window (`--chat new`) in the item worktree on the item branch.
   Slices run sequentially; one writer per worktree; the item's verification
   runs after each slice, and the item merges once at close. Ordered batches
   (expand -> migrate -> contract) change the order, not this dispatch shape.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Document-system rules for slice Spec naming and front-matter: `../osp-workflow/doc-system.md`.
- Slice delivery: `../osp-feature/routes/feature-agile.md`.
- Size rubric: `../osp-triage/triage.md`.
- The decomposition decision is recorded in `.osp/plan.md` before the implement
  dispatch.

## Stop

- Stop at the decomposition decision: no implementation, no dispatch
  execution, no size re-grade. No new client gate: existing framing/decision
  tickets carry any client question the decision surfaces.
- Never self-accept.