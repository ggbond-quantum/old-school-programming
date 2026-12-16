---
name: osp-spec
description: '[Design & refactoring] Write the implementation spec for engineer or ui-designer: scope, acceptance criteria with evidence, technical refs, and non-goals. Replaces the retired Plan document type. Not for product intent, a TRD, or an ADR.'
---

# OSP Spec

Write the implementation spec for engineer or ui-designer: scope, acceptance criteria with evidence, technical refs, and non-goals.

## Trigger

- Before implementation starts, one Spec per outcome or work item; it is the
  durable acceptance record a builder works from.
- A T-small fix may keep `.osp/plan.md` as its session record; the Spec is
  required when acceptance must survive the session or another role must verify
  it.
- Not for product intent, a technical-route decision, or an architecture
  decision.

## Procedure

1. Read the inputs: the PRD phase entry and its feature IDs; the affected SAD
   views, the change TRD, and any ADR that constrains the work; the template
   variant: feature, bug, refactor, experiment, or algorithm note; the parent
   Spec when the work item is a child.
2. Pick the template variant from `templates/spec/` and name the file
   `docs/specs/<yyyy-mm-dd>-<slug>.md`.
3. Write the background in two to four sentences and set `traces_to` to the PRD
   phase entry or the decision record.
4. State the scope in and out, and the non-goals.
5. Write every acceptance criterion as a `- [ ]` line with the evidence that
   proves it: a command, a test, or an observable result.
6. Link the technical refs: the SAD views, the TRD, and the ADRs.
7. List the open questions with an owner and a revisit condition.
8. Run the done checklist; hand it to the reviewer; commit it before design or
   implementation consumes it.
9. Never edit an accepted Spec's criteria silently; a change goes through the
   change-control route.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Document-system rules for Spec naming and freezing: `../osp-workflow/doc-system.md`.
- Outputs: `docs/specs/<yyyy-mm-dd>-<slug>.md`, the board row's primary
  document, and the worklog entry.
- Every criterion is checkable and names its evidence; `traces_to` resolves and
  every technical constraint links to the SAD, TRD, or ADR.
- The scope and non-goals are explicit; no open question lacks an owner; the
  reviewer evidence check passed before the done move.
- Done evidence: the path, the criterion list with evidence, the links, the
  review verdict, and the board row.

## Stop

- A criterion without evidence: not done; write the evidence or drop it.
- A technical route decision inside the Spec: route it to the TRD or an ADR.
- A Spec that spans several outcomes: split it.
- No product intent or market claims (PRD), no technical-route decision (TRD),
  no architecture decision (ADR), no sequencing (board).
- No second Spec for the same outcome; supersede the old one.
- Never self-accept.
