# Correct Course (OSP)

## Purpose

Manage a significant change without losing the evidence trail: work out what it
touches, offer real options, decide once, and write the decision down.

## When / When not

Use when a change spans more than one artifact: the Spec, the PRD phase, the
architecture documents, or the board. Not for a local fix inside one Spec, a
brand-new feature, or a diagnosis that is still open.

## Inputs

| Input | Where | Required |
|---|---|---|
| Active Spec | `docs/specs/<yyyy-mm-dd>-<slug>.md` | yes |
| Session checklist | `.osp/plan.md` | yes |
| Board | `.osp/kanban.md` | yes |
| PRD overview and current phase | `docs/prd/index.md`, `docs/prd/<date>-p<n>.md` | yes for T-large |
| SAD and decision log; a change TRD when one exists | `docs/sad/`; `docs/trd/` | if present |
| Decisions | `docs/adr/` | if present |
| Trigger evidence | failing test output, repro command, incident note, or the user's decision with its source | yes |

If the trigger cannot be stated as "what changed and why now", halt. If the
active Spec is missing and the task is T-small, use the normal fix loop instead.

## Procedure

1. **Confirm the trigger.** Write one paragraph with the evidence and classify
   it: requirement change, discovery, defect, or external constraint. Halt and
   ask when the evidence is missing or contradictory.
2. **Walk the impact checklist.** Mark each group `[x]` done, `[N/A]`, or `[!]`
   needs action:
   - Spec: which criteria stay, change, or are removed; is each still checkable?
   - PRD: the affected phase features, behavior, states, and phase table.
   - Architecture: the affected SAD views, and whether an ADR is superseded.
   - Change TRD: only when a major technical route changes.
   - Board: affected rows, their status, and whether completed work must roll
     back.
   - Code and tests: touched files, failing tests, data or compatibility impact.
   - Boundaries and risk: frozen paths, hooks, security constraints, and blast
     radius on other Specs and their order.
3. **Develop at least two real options.** Adjustment (change criteria or order),
   rollback (revert completed work to simplify), and scope reduction are the
   defaults. For each: what changes, risk, relative effort, which milestone
   slips, and whether it is reversible. Recommend one with reasons; do not
   present hours or days as commitments.
4. **Draft before/after proposals.** For each artifact show the old and the new
   text plus the evidence that motivates it. Resolve one at a time
   (incremental) or all at once (batch).
5. **Record the decision.** Follow `osp-adr` for each non-obvious decision, with
   the trigger evidence in Context. Write no ADR when the user rejects every
   option.
6. **Amend the active Spec.** Follow `osp-spec`: add, replace, or remove
   criteria and update `traces_to` when the trace moved. Show the exact diff; a
   done criterion that must change needs a new Spec, never a silent uncheck.
7. **Block the board row.** Set the affected row to `blocked` through the board
   tool and record the one-line reason in the ADR's Context and in
   `.osp/plan.md`. New work gets a new Spec and a new row; never expand an old
   row's scope. Leave a done row alone unless rollback was approved, and then
   give it a compensating Spec and row.
8. **Hand off by scope.** Minor: one Spec — hand to the engineer and
   `old-school-programming`. Moderate: a Spec split or board re-sequence — hand
   to the PM and engineer. Major: a PRD, SAD, ADR, or TRD change — hand to the
   PM and architect, then `osp-decompose` when the item is T-large. Name
   recipients and the evidence that will prove completion.
9. **Report.** Trigger, scope, options considered, decision, changed paths,
   blocked rows, the first recovery step, and where approval was recorded.

## Outputs

- The ADR(s), or a recorded "no decision", plus the amended Spec with its diff,
  the updated `.osp/plan.md`, and the blocked row (or a "no row affected"
  statement).
- The report above; no separate artifact.

## Gates

- Every impact group is walked; none skipped silently.
- Every surviving proposal is approved by the client, and the approval is
  recorded.

## Failure and stop rules

- Evidence contradicts a PRD goal: treat it as major, not minor.
- No acceptable option: stop and ask; do not force a change.
- The user rejects every proposal: record the outcome and write no ADR.

## Boundaries

- No implementation beyond the approved minor handoff, no work outside the
  listed inputs, and no new document type; document locations belong to
  `doc-system`.
