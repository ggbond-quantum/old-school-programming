---
name: osp-correct-course
description: '[Process & team] Assess a major mid-execution change, record the ADR, amend the active Spec, and block the affected board row. Not for a small fix, a new feature, or an open diagnosis.'
---

# Correct Course

## Trigger

- New evidence invalidates an approved Spec or decision: a failing test, a
  discovered constraint, a stakeholder decision, a wrong requirement.
- A major mid-execution change spanning more than one artifact: Spec, PRD
  phase, architecture documents, or board.
- Not for a small fix, a brand-new feature, or an open diagnosis.

## Procedure

1. **Confirm the trigger.** One paragraph with the evidence, classified:
   requirement change, discovery, defect, or external constraint. Halt and ask
   when evidence is missing or contradictory, or the trigger cannot be stated
   as "what changed and why now". No active Spec on a T-small task: normal fix
   loop.
2. **Walk the impact checklist.** Mark each group `[x]`, `[N/A]`, or `[!]`
   needs action: Spec criteria; PRD phase; affected SAD views and superseded
   ADRs; change TRD only for a major technical route change; board rows and
   rollback; touched code/tests and data or compatibility impact; frozen
   paths, hooks, security constraints, and blast radius on other Specs.
3. **Develop at least two real options.** Defaults: adjustment, rollback,
   scope reduction. For each: what changes, risk, relative effort, milestone
   slip, reversibility. Recommend one with reasons; never present hours or
   days as commitments.
4. **Draft before/after proposals.** Per artifact: old and new text plus the
   motivating evidence. Resolve incrementally or in one batch.
5. **Record the decision.** Follow `osp-adr` for each non-obvious decision,
   with the trigger evidence in Context. No ADR when the user rejects every
   option.
6. **Amend the active Spec.** Follow `osp-spec`: add, replace, or remove
   criteria; update `traces_to` when the trace moved. Show the exact diff; a
   done criterion that must change needs a new Spec, never a silent uncheck.
7. **Block the board row.** Set the affected row to `blocked` through the
   board tool; record the reason in the ADR's Context and `.osp/plan.md`. New
   work gets a new Spec and row. A done row stays unless rollback was
   approved, then a compensating Spec and row.
8. **Hand off by scope.** Minor (one Spec) → engineer + `osp-build`; moderate
   (Spec split or board re-sequence) → PM + engineer; major (PRD, SAD, ADR, or
   TRD change) → PM + architect; a T-large item enters the refactor lane. Name
   recipients and the proving evidence.
9. **Report.** Trigger, scope, options, decision, changed paths, blocked rows,
   first recovery step, where approval was recorded.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Document-system contract: `../osp-workflow/doc-system.md`.
- Inputs: the active Spec `docs/specs/<yyyy-mm-dd>-<slug>.md`, `.osp/plan.md`,
  trigger evidence, `.osp/kanban.md`, PRD/SAD/TRD/ADR when present. Outputs:
  ADR(s) or a recorded "no decision", the amended Spec with its diff, the
  updated `.osp/plan.md`, the blocked row or "no row affected", the report.
- Every impact group is walked; every surviving proposal is client-approved
  and the approval is recorded.

## Stop

- Evidence contradicts a PRD goal: treat it as major, not minor.
- No acceptable option: stop and ask; do not force a change.
- The user rejects every proposal: record the outcome, write no ADR.
- No implementation beyond the approved minor handoff; no new document type.
- Never self-accept.