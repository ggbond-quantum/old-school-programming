---
name: osp-correct-course
description: '[Process & team] Assess a major mid-execution change, record the ADR, amend the active Spec, and block the affected board row. Not for a small fix, a new feature, or an open diagnosis.'
---

# Correct Course (OSP)

Manage a significant change without losing the evidence trail.

## Trigger

- New evidence invalidates an approved Spec or decision: a failing test, a discovered constraint, a stakeholder decision, or a requirement that turned out wrong.
- A major mid-execution change spanning more than one artifact: the Spec, the PRD phase, the architecture documents, or the board.
- Not for a small fix, a brand-new feature, or a diagnosis that is still open.

## Procedure

Manage a significant change without losing the evidence trail: work out what it touches, offer real options, decide once, and write the decision down. A local fix inside one Spec, a brand-new feature, or a still-open diagnosis does not belong here.

1. **Confirm the trigger.** Write one paragraph with the evidence and classify it: requirement change, discovery, defect, or external constraint. Halt and ask when the evidence is missing or contradictory. If the trigger cannot be stated as "what changed and why now", halt; if the active Spec is missing and the task is T-small, use the normal fix loop instead.
2. **Walk the impact checklist.** Mark each group `[x]` done, `[N/A]`, or `[!]` needs action: Spec criteria; PRD phase features/behavior/states; affected SAD views and superseded ADRs; change TRD only when a major technical route changes; board rows and rollback; touched code/tests and data or compatibility impact; frozen paths, hooks, security constraints, and blast radius on other Specs.
3. **Develop at least two real options.** Adjustment (change criteria or order), rollback (revert completed work to simplify), and scope reduction are the defaults. For each: what changes, risk, relative effort, which milestone slips, and reversibility. Recommend one with reasons; never present hours or days as commitments.
4. **Draft before/after proposals.** For each artifact show the old and new text plus the motivating evidence. Resolve incrementally or in one batch.
5. **Record the decision.** Follow `osp-adr` for each non-obvious decision, with the trigger evidence in Context. Write no ADR when the user rejects every option.
6. **Amend the active Spec.** Follow `osp-spec`: add, replace, or remove criteria and update `traces_to` when the trace moved. Show the exact diff; a done criterion that must change needs a new Spec, never a silent uncheck.
7. **Block the board row.** Set the affected row to `blocked` through the board tool and record the one-line reason in the ADR's Context and `.osp/plan.md`. New work gets a new Spec and row; never expand an old row's scope. Leave a done row alone unless rollback was approved, then give it a compensating Spec and row.
8. **Hand off by scope.** Minor (one Spec) → engineer and `osp-build`; moderate (Spec split or board re-sequence) → PM and engineer; major (PRD, SAD, ADR, or TRD change) → PM and architect; a T-large item enters the refactor lane. Name recipients and the evidence that will prove completion.
9. **Report.** Trigger, scope, options considered, decision, changed paths, blocked rows, the first recovery step, and where approval was recorded.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Artifact paths, statuses, and document locations: `../osp-workflow/doc-system.md` (`doc-system` owns them).
- Inputs: active Spec `docs/specs/<yyyy-mm-dd>-<slug>.md` and `.osp/plan.md` (required); `.osp/kanban.md`; PRD overview/phase for T-large; SAD, decision log, change TRD, and ADRs when present; trigger evidence — failing test output, repro command, incident note, or the user's decision with its source (required).
- Outputs: the ADR(s) or a recorded "no decision"; the amended Spec with its diff; the updated `.osp/plan.md`; the blocked row or a "no row affected" statement; the report above.
- Every impact group is walked; every surviving proposal is approved by the client and the approval is recorded.

## Stop

- Evidence contradicts a PRD goal: treat it as major, not minor. If the trigger cannot be stated as "what changed and why now", halt.
- No acceptable option: stop and ask; do not force a change.
- The user rejects every proposal: record the outcome and write no ADR.
- No implementation beyond the approved minor handoff, no work outside the listed inputs, and no new document type; document locations belong to `doc-system`.
- Never self-accept.
