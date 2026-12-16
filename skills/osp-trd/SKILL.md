---
name: osp-trd
description: '[Requirements & product] Write the change-level TRD only when a major technical route changes, one per phase, with only the chapters its scale includes. Not for the SAD, the Spec, or an ADR.'
---

# OSP TRD

One change-level TRD per phase, only when a major technical route changes,
with only the chapters its scale includes.

## Trigger

- The repeat is confirmed and the six dimensions show a **major** route
  change: a new algorithm, interface or protocol, store or transport, or a
  change invalidating an architecture assumption. A T-medium change of that
  kind uses one too; T-large does not automatically need one.
- Not for routine changes the Spec can constrain (version upgrade, refactor
  behind the same interface, tuning inside the route, error handling, a new
  field), nor for the SAD, Spec, or an ADR.

## Procedure

1. Confirm trigger and phase; missing either → stop, put constraints in the
   Spec.
2. Start in the requirements stage right after the repeat; the architecture
   design stage fills the route chapters and freezes it before acceptance.
   A TRD opened at framing and never finalized blocks the done gate.
3. Read the parent Spec and its acceptance criteria; the accepted ADR(s)
   this change implements; affected SAD views and scan artifacts; the phase.
4. Name `docs/trd/<yyyy-mm-dd>-p<n>-<slug>/`; scaffold from `templates/trd/`.
5. Fill `01_scope` (Spec traceability, constraints) and `02_sad-impact`
   (views touched, alternatives) first.
6. Fill the chapters the scale includes: data model, behavior, interfaces,
   events, file safety, NFR, observability. `templates/trd/index.md` owns the
   chapter map and word budgets. quick/standard/full follow the technical
   span, not the work-item tier; scale may move up, never down.
7. Write `10_test-strategy` (RED, GREEN, regression) and `11_rollout-rollback`
   with the monitoring that proves the rollback.
8. Fill `13_write-back-ownership` and `14_review-checklist`; link the Spec,
   SAD views, and every implemented ADR.
9. Hand it to `osp-doc-review`; fix or defer every Blocker/High with an
   owner. Commit with the document batch; the TRD freezes when accepted.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Document-system contract: `../osp-workflow/doc-system.md`.
- Trigger holds, phase named; every included chapter filled or N/A with a
  reason; Spec/SAD/ADR links resolve; test strategy and rollback concrete;
  no open Blocker or High from review.
- Done evidence: paths, scale, chapter list, links, review verdict,
  docs-index rebuild, the parent Spec's link block, worklog entry.

## Stop

- No trigger: no TRD; constraints go in the Spec.
- A decision without an ADR: write the ADR first; never hide it here.
- A blank chapter without N/A: not done. A scale below the tier: refused.
- No SAD content, Spec criteria, ADR rationale, or board sequencing.
- No living TRD: a new change gets a new TRD; a closed one is archived.
- Never self-accept.