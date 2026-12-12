# Correct Course (OSP)

## Purpose

Manage a significant change without losing the evidence trail: work out what it
touches, offer real options, decide once, and write the decision down. This
skill never widens scope silently — new work gets a new Spec and a new board
row, and existing commitments are amended only with visible before/after edits
and user approval.

## When / When not

Use when:

- new evidence invalidates part of an approved Spec or decision;
- a Spec criterion is wrong, unreachable, or incomplete;
- an architecture assumption fails and the ADR or TRD must change;
- a defect forces a design change larger than a local fix.

Do not use it for a small fix inside one Spec (finish it with
`old-school-programming`, adding an ADR only if a real decision was made), for
a brand-new feature request (`osp-prd` and `osp-decompose` own it), while the
diagnosis is still open (reproduce and isolate first), or when the user only
wants an opinion (say it, write no artifact).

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
   - Change TRD: only when the technical route changes.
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
   text plus the evidence that motivates it. Stop on each proposal for approve,
   edit, or skip (incremental), or present them all and resolve (batch).
5. **Record the decision.** After the user approves the direction, follow
   `osp-adr`: one ADR with the trigger evidence in Context, the decision, the
   alternatives, the consequences, and the mandatory plain-language summary. Set
   `accepted` only after approval; never edit a decided ADR.
6. **Amend the active Spec.** Follow `osp-spec`: add, replace, or remove `- [ ]`
   criteria so the evidence gate stays honest, update `traces_to` when the trace
   moved, and adjust the background when scope shifted. Never check a criterion
   without evidence and never rewrite the Spec wholesale. Show the exact diff.
7. **Block the board row.** Set the affected row to `blocked` through the board
   tool and record the one-line reason in the ADR's Context and beside the row
   id in `.osp/plan.md`. New work gets a new Spec and a new row; never expand an
   old row's scope. Leave done rows alone unless rollback was approved, and then
   create a compensating Spec and row rather than reopening history.
8. **Hand off by scope.** Minor: one Spec, no PRD or architecture change — hand
   to the engineer and `old-school-programming`. Moderate: a Spec split or a
   board re-sequence — hand to the PM and engineer with the updated Spec. Major:
   a PRD, SAD, ADR, or TRD change — hand to the PM and architect, then re-run
   `osp-decompose` for the affected area. Name recipients and the evidence that
   will prove completion.
9. **Report.** Trigger, scope, options considered, decision, changed paths,
   blocked rows, the first recovery step, and where approval was recorded.

## Outputs

- One ADR, the amended Spec, the updated `.osp/plan.md`, and the blocked board
  row, or a report stating that no row was affected.

## Gates

- The trigger has a reachable source and a stated classification.
- Every impact group was walked; no group skipped silently.
- At least two options with trade-offs; the proposals show old and new text.
- The ADR names the artifacts and rows it changes, and it is accepted only after
  approval.
- The Spec criteria stay checkable and evidence-backed; `.osp/plan.md` mirrors
  them exactly.

## Failure and stop rules

- Trigger unclear: halt; no proposal without a stated cause.
- Evidence contradicts a PRD goal: treat it as major, not minor.
- No acceptable option: stop and ask; do not force a change.
- A done criterion must change: create a new Spec; never silently uncheck.
- The user rejects every proposal: record the outcome and write no ADR.

## Done and evidence

Show the ADR, the before/after Spec diff, the blocked row (or a "no row
affected" statement), the new Spec and row when scope grew, and the recorded
approval.

## Boundaries

- No silent scope widening, no done-gate bypass, and no hand-edited board
  statuses.
- No rewriting decided ADRs; supersede them.
- No implementation inside this skill beyond the approved minor handoff.
- No time estimates treated as commitments, and no new document locations.
