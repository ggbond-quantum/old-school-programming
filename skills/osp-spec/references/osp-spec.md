# OSP Spec

## Purpose

The implementation spec a builder works from: what to build, what is in and out
of scope, and what evidence proves each acceptance criterion. The Spec replaces
the retired Plan document type.

## When / When not

Use before implementation starts, one Spec per outcome. A T-small fix may keep
`.osp/plan.md` as its session record; the Spec is required when acceptance must
survive the session or another role must verify it.

Do not use it for product intent (PRD), a technical-route decision (TRD), an
architecture decision (ADR), or sequencing (the board).

## Inputs

- The PRD phase entry and its feature IDs.
- The affected SAD views, the change TRD, and any ADR that constrains the work.
- The template variant: feature, bug, refactor, experiment, or algorithm note.
- The parent Spec when the work item is a child.

## Procedure

1. Pick the template variant from `templates/spec/` and name the file
   `docs/specs/<yyyy-mm-dd>-<slug>.md`.
2. Write the background in two to four sentences and set `traces_to` to the PRD
   phase entry or the decision record.
3. State the scope in and out, and the non-goals.
4. Write every acceptance criterion as a `- [ ]` line with the evidence that
   proves it: a command, a test, or an observable result.
5. Link the technical refs: the SAD views, the TRD, and the ADRs.
6. List the open questions with an owner and a revisit condition.
7. Run the done checklist; hand it to the reviewer; commit it before design or
   implementation consumes it.
8. Never edit an accepted Spec's criteria silently; a change goes through the
   change-control route.

## Outputs

- `docs/specs/<yyyy-mm-dd>-<slug>.md`.
- The board row's primary document and the worklog entry.

## Gates

- Every criterion is checkable and names its evidence.
- `traces_to` resolves; every technical constraint links to the SAD, TRD, or ADR.
- The scope and the non-goals are explicit; no open question lacks an owner.
- The reviewer evidence check passed before the done move.

## Failure and stop rules

- A criterion without evidence: not done; write the evidence or drop the
  criterion.
- A technical route decision inside the Spec: route it to the TRD or an ADR.
- A Spec that spans several outcomes: split it.

## Done and evidence

Show the path, the criterion list with evidence, the links, the review verdict,
and the board row.

## Boundaries

- No product intent or market claims (PRD), no technical-route decision (TRD),
  no architecture decision (ADR), no sequencing (board).
- No second Spec for the same outcome; supersede the old one.
