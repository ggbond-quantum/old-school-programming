---
name: osp-spec
description: '[Design & refactoring] Write the implementation spec for engineer: scope, acceptance criteria with evidence, technical refs, and non-goals. Replaces the retired Plan document type. Not for product intent, a TRD, or an ADR.'
---

# OSP Spec

The implementation spec for engineer: scope, acceptance criteria with
evidence, technical refs, non-goals.

## Trigger

- Before implementation, one Spec per outcome or work item — the durable
  acceptance record a builder works from.
- A T-small fix may keep `.osp/plan.md` as its session record; the Spec is
  required when acceptance must survive the session or another role verifies
  it.
- Not for product intent or a technical-route/architecture decision.

## Procedure

1. Read the PRD phase entry and feature IDs; affected SAD views, the change
   TRD, constraining ADRs; the item Spec for a slice, or the parent Spec for
   an Experiment child.
2. Pick the variant from `templates/spec/` — feature, bug, refactor,
   experiment, or algorithm note — and name
   `docs/specs/<yyyy-mm-dd>-<slug>.md`.
3. Background in two to four sentences; `traces_to` the PRD phase entry or
   decision record.
4. Scope in and out; non-goals.
5. Every acceptance criterion is a `- [ ]` line naming its evidence: a
   command, a test, or an observable result.
6. Link the technical refs: SAD views, TRD, ADRs.
7. Open questions with an owner and a revisit condition.
8. Run the done checklist; hand to the reviewer; commit before design or
   implementation consumes it.
9. Never edit an accepted Spec's criteria silently; changes go through
   change control.
- A UI-bearing Spec carries `## UI design` copied from the confirmed
  `osp-problem-definition` frontier: screens and states, interactions and
  revert paths, visual direction, accessibility, engine/asset budgets, and UI
  acceptance evidence.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Document-system contract: `../osp-workflow/doc-system.md`.
- Every criterion checkable with named evidence; `traces_to` resolves;
  technical constraints link to SAD/TRD/ADR; scope and non-goals explicit;
  no ownerless open question; reviewer evidence check passed before done.
- Done evidence: path, criterion list with evidence, links, review verdict,
  board row (the Spec is its primary document), worklog entry.

## Stop

- A criterion without evidence: write the evidence or drop it.
- A technical route decision inside the Spec: route to the TRD or an ADR.
- A UI-bearing Spec without `## UI design`, or with unconfirmed UI details:
  return to `osp-problem-definition`.
- A Spec spanning several outcomes: split it.
- No PRD intent, TRD decision, ADR rationale, or board sequencing.
- No second Spec for the same outcome; supersede the old one.
- Never self-accept.