---
name: osp-correct-course
description: 'Assess a significant mid-execution change across PRD, TRD, Spec, and Plan, record the decision as an ADR, amend the active Spec and Plan, and block the affected kanban row. Use when the user says "correct course" or "propose a change" during execution.'
---

# Correct Course (OSP)

Manage a significant change without losing the evidence trail. The trigger may be a failing test, a discovered constraint, a stakeholder decision, or a requirement that turned out wrong. Work out what it touches, offer real options, decide once, and write the decision down.

This skill never widens scope silently. New work gets a new Spec and a new board row; existing commitments are amended only with visible before/after edits and user approval.

## When to use

- New evidence invalidates part of an approved plan.
- A Spec criterion is wrong, unreachable, or incomplete.
- An architecture assumption fails and the TRD must change.
- A defect forces a design change larger than a local fix.

## When not to use

- A small fix inside one Spec: finish it with the old-school-programming skill; add an ADR only if a real decision was made.
- A brand-new feature request: run `osp-prd` and `osp-create-epics-and-stories`.
- Diagnosis is still open: reproduce and isolate first; a change proposal without a cause is a guess.
- The user only wants an opinion: say it, but do not write artifacts.

## Inputs

| Input | Where | Required |
|---|---|---|
| Active Spec | `docs/specs/<yyyy-mm-dd>-<slug>.md` | yes |
| Session checklist | `.osp/plan.md` | yes |
| Board | `.osp/kanban.md` | yes |
| PRD | `docs/prd/<yyyy-mm-dd>-<slug>/` (all six files) | yes for T-large |
| TRD | `docs/trd/<yyyy-mm-dd>-<slug>/architecture.md`, `conventions.md` | optional |
| Decisions | `docs/adr/` | optional |
| Trigger evidence | failing test output, repro command, incident note, user decision with source | yes |

If the trigger cannot be stated as "what changed and why now", halt. If the active Spec is missing and the task is T-small, use the normal fix loop instead.

## Procedure

1. **Confirm the trigger.** Write one paragraph with the evidence. Classify it: requirement change, discovery, defect, or external constraint. If the evidence is missing or contradictory, halt and ask.
2. **Pick a review mode.** Incremental (present each proposal; approve, edit, or skip) or batch (all proposals together). Default to incremental.
3. **Run the impact checklist.** Work through the groups interactively; mark each item `[x]` done, `[N/A]`, or `[!]` needs action.
   - Spec: which criteria stay, change, or are removed; is each still checkable?
   - PRD: affected features, flows, business rules, milestone, structure.
   - TRD: architecture, module boundaries, key flows, conventions; which ADR is superseded?
   - Plan: stage, mirrored criteria, write-back items.
   - Board: affected rows, their status, whether completed work must roll back.
   - Code and tests: touched files, failing tests, data or compatibility impact.
   - Boundaries: frozen paths, hooks, security constraints.
   - Risk: blast radius on other Specs and their order.
4. **Develop at least two real options.** Direct adjustment (change criteria or order), rollback (revert completed work to simplify), and MVP review (reduce scope or goal) are the defaults. For each: what changes, risk, relative effort, which milestone slips, and whether it is reversible. Recommend one with reasons. Do not present hours or days as commitments.
5. **Draft before/after proposals.** For each artifact show old and new text plus the evidence that motivates it.
   - Spec criterion: exact lines, with the old evidence no longer holding.
   - PRD section: current text, proposed text, impact on scope.
   - TRD: component or pattern, diagram note, ripple effects.
   - Flow and UX: screen, state, or flow change and its user impact.
   In incremental mode, stop on each proposal for approve, edit, or skip. In batch mode, present them all, then resolve.
6. **Write the ADR.** After the user approves the direction, run `/osp-doc adr` and fill `docs/adr/<yyyy-mm-dd>-<slug>.md`: Context (trigger, evidence, affected artifacts), Decision (one or two imperative sentences), Alternatives considered (each option and why it lost), Consequences (what it buys, what it costs, follow-ups, which Specs and rows change). Set status `accepted` only after approval. Never edit a decided ADR; supersede it.
7. **Amend the active Spec and Plan.** Add, replace, or remove `- [ ]` criteria so the evidence gate stays honest, update `traces_to` if the trace moved, and adjust Background when scope shifted. Mirror the same checklist in `.osp/plan.md`. Never check a criterion without evidence and never rewrite the Spec wholesale. Show the exact diff to the user.
8. **Adjust the board.** Move the affected row to blocked: `python scripts/osp_board.py move <id> blocked`. Record the one-line reason in the ADR's Context and beside the row id in `.osp/plan.md`; the board command changes status only. New work gets a new Spec and a new row through `add`; never expand an old row's scope. Leave done rows alone unless rollback was approved, and then create a new compensating Spec and row rather than reopening history.
9. **Hand off by scope.** Minor: one Spec, no PRD or TRD change — hand to the engineer role and the old-school-programming skill. Moderate: Spec split or board re-sequence — hand to the product manager and engineer, with the updated Plan. Major: PRD or TRD change — hand to the product manager and architect, then re-run `osp-create-epics-and-stories` for the affected area. Name recipients and the evidence that will prove completion.
10. **Report.** Trigger, scope, options considered, decision, changed paths, blocked rows, the first recovery step, and where approval was recorded.

## Decision points

- Trigger unclear: halt; no proposal without a stated cause.
- Evidence contradicts a PRD goal: treat as major, not minor.
- No acceptable option: stop and ask; do not force a change.
- A done criterion must change: accept the gate cost and create a new Spec; never silently uncheck.
- User rejects every proposal: record the outcome in the report and write no ADR.

## Done when

- The ADR exists with all four sections and an honest status.
- The Spec and `.osp/plan.md` carry the approved edits, shown as before/after.
- The affected board row is blocked, or the report states no row was affected.
- New work exists as a new Spec and a new row.
- Approval is recorded and the handoff is named.

## Quality checklist

- [ ] Trigger has a reachable source
- [ ] All impact groups walked, none skipped silently
- [ ] At least two options with trade-offs
- [ ] Proposals show old and new text
- [ ] ADR names the artifacts and rows it changes
- [ ] Spec criteria stay checkable and evidence-backed
- [ ] Plan mirrors the Spec exactly
- [ ] Board changed only through the tool
- [ ] Scope classification matches the artifacts touched
- [ ] No unapproved edits survive

## Boundaries

- No silent scope widening and no done-gate bypass.
- No hand-edited board statuses.
- No rewriting decided ADRs; supersede them.
- No implementation inside this skill beyond the approved minor handoff.
- No time estimates treated as commitments, and no new document locations.
