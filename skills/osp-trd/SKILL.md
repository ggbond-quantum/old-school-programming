---
name: osp-trd
description: '[Requirements & product] Write the change-level TRD only when a major technical route changes, one per phase, with only the chapters its scale includes. Not for the SAD, the Spec, or an ADR.'
---

# OSP TRD

Write the change-level TRD only when a major technical route changes, one per phase, with only the chapters its scale includes.

## Trigger

- Problem definition is complete and the six dimensions show a **major**
  technical-route change: a new algorithm, a new interface or protocol, a new
  store or transport, or a change that invalidates an architecture assumption.
- A T-medium change that makes such a change uses one too; T-large does not
  automatically need one.
- Not for a routine change the Spec can constrain: a dependency version
  upgrade, a refactor behind the same interface, performance tuning inside the
  current route, an error-handling adjustment, or a new field.
- Not for the SAD, the Spec, or an ADR.

## Procedure

1. Confirm the trigger and the phase. If either is missing, stop and record the
   constraints in the Spec instead.
2. Start in the requirements stage, right after the repeat is confirmed; the
   architecture design stage fills the route chapters and freezes it before
   acceptance. A TRD opened at framing and never finalized blocks the done
   gate.
3. Read the inputs: the parent Spec and its acceptance criteria; the accepted
   ADR(s) for the decisions this change implements; the affected SAD views and
   any scan artifacts; the phase the change belongs to, when the product uses
   phases.
4. Name the change `docs/trd/<yyyy-mm-dd>-p<n>-<slug>/` and scaffold it from
   `templates/trd/`.
5. Fill `01_scope` (Spec traceability and constraints) and `02_sad-impact`
   (views touched and alternatives) first; they frame the rest.
6. Fill the chapters the scale includes: data model, behavior, interfaces,
   events, file safety, NFR, and observability. `templates/trd/index.md` owns
   the chapter map and the word budgets. quick, standard, and full follow the
   technical span of the change, not the work-item tier: only the chapters the
   scale includes are created, and the scale may move up, never down.
7. Write `10_test-strategy` (RED, GREEN, regression) and `11_rollout-rollback`
   with the monitoring that proves the rollback.
8. Fill `13_write-back-ownership` and `14_review-checklist`; link the Spec, the
   SAD views, and every ADR the change implements.
9. Hand it to `osp-doc-review`; fix or defer every Blocker/High with an owner.
10. Commit with the document batch; the TRD freezes when accepted.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Document-system rules for the TRD type and containers: `../osp-workflow/doc-system.md`.
- Outputs: `docs/trd/<yyyy-mm-dd>-p<n>-<slug>/` with only the chapters of its
  scale; the link block in the parent Spec and the worklog entry.
- The trigger holds and the phase is named; every chapter the scale includes is
  filled or marked N/A with a reason.
- Spec, SAD, and ADR links resolve; test strategy and rollback are concrete;
  `osp-doc-review` returned no open Blocker or High.
- Done evidence: the paths, the scale, the chapter list, the links, the review
  verdict, and the docs-index rebuild.

## Stop

- No trigger: no TRD; put the constraints in the Spec.
- A decision without an ADR: write the ADR first; never hide it in the TRD.
- A chapter left blank without N/A: not done.
- A scale below the tier: refused; scale up only.
- No architecture content (SAD), no acceptance criteria (Spec), no decision
  rationale (ADR), no sequencing (board).
- No living TRD: a new change gets a new TRD; a closed one is archived.
- Never self-accept.
