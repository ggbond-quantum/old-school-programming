# OSP TRD

## Purpose

The technical requirements for one change. A TRD exists only when a major
technical route changes; a routine change carries its constraints in the Spec.

## When / When not

Use when problem definition is complete and the change is a **major**
technical-route change: a new algorithm, a new interface or protocol, a new
store or transport, or a change that invalidates an existing architecture
assumption. A T-medium change that makes such a change uses one too; T-large
does not automatically need one.

Not a TRD: a dependency version upgrade, a refactor behind the same interface,
performance tuning inside the current route, an error-handling adjustment, or a
new field. The Spec constrains those.

Start it in the requirements stage, right after the repeat is confirmed; the
architecture design stage fills the route chapters and freezes it before
acceptance. A TRD opened at framing and never finalized blocks the done gate.

Do not use it to describe the current architecture (SAD), to state acceptance
(Spec), or to record why a decision was made (ADR).

## Inputs

- The parent Spec and its acceptance criteria.
- The accepted ADR(s) for the decisions this change implements.
- The affected SAD views and any scan artifacts.
- The phase the change belongs to, when the product uses phases.

## Scale

`templates/trd/index.md` owns the chapter map and the word budgets; this
contract never repeats them. quick, standard, and full follow the technical
span of the change, not the work-item tier: only the chapters the scale includes
are created, and the scale may move up, never down.

## Procedure

1. Confirm the trigger and the phase. If either is missing, stop and record the
   constraints in the Spec instead.
2. Name the change `docs/trd/<yyyy-mm-dd>-p<n>-<slug>/` and scaffold it from
   `templates/trd/`.
3. Fill `01_scope` (Spec traceability and constraints) and `02_sad-impact`
   (views touched and the alternatives) first; they frame the rest.
4. Fill the chapters the scale includes: data model, behavior, interfaces,
   events, file safety, NFR, and observability.
5. Write `10_test-strategy` (RED, GREEN, regression) and `11_rollout-rollback`
   with the monitoring that proves the rollback.
6. Fill `13_write-back-ownership` and `14_review-checklist`; link the Spec, the
   SAD views, and every ADR the change implements.
7. Hand the TRD to `osp-doc-review`; fix or defer every Blocker/High with an
   owner.
8. Commit with the document batch; the TRD freezes when accepted.

## Outputs

- `docs/trd/<yyyy-mm-dd>-p<n>-<slug>/` with only the chapters of its scale.
- The link block in the parent Spec and the worklog entry.

## Gates

- The trigger holds and the phase is named.
- Every chapter the scale includes is filled or marked N/A with a reason.
- Spec, SAD, and ADR links resolve; test strategy and rollback are concrete.
- `osp-doc-review` returned no open Blocker or High.

## Failure and stop rules

- No trigger: no TRD; put the constraints in the Spec.
- A decision without an ADR: write the ADR first; never hide it in the TRD.
- A chapter left blank without N/A: not done.
- A scale below the tier: refused; scale up only.

## Done and evidence

Show the paths, the scale, the chapter list, the links, the review verdict, and
the docs-index rebuild.

## Boundaries

- No architecture content (SAD), no acceptance criteria (Spec), no decision
  rationale (ADR), no sequencing (board).
- No living TRD: a new change gets a new TRD; a closed one is archived.
