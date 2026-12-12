# PRD (OSP)

## Purpose

The business consensus baseline: what the product is for, which features exist,
and what each phase delivers. A major change goes through a new phase instead of
an ad-hoc edit.

## When / When not

Use as soon as problem definition is complete and the repeat is confirmed:

- open a new phase for a new feature or a major change;
- update the current phase while it is open;
- validate the baseline without editing it.

A T-small fix keeps its small Spec as the requirement artifact and skips this
step; it touches the PRD only when the work changes product scope.

Do not use it for a technical route (TRD), the current architecture (SAD), an
implementation spec (Spec), UX methodology, or a second "current" copy.

## Inputs

- The client's words and any research notes under `docs/research/`.
- The existing overview, the current phase document, and the previous phase.
- The feature IDs that Specs and the board already reference.

## Structure

`docs/prd/index.md` is the living overview:

- the product in one paragraph, its users, and the problem it solves;
- the functional framework (what the product provides, grouped);
- the phase table: phase, date, scope in one line, status;
- the change comparison: what moved between the previous phase and this one;
- the business flow (Mermaid allowed);
- the open questions with an owner and a revisit condition.

`docs/prd/<yyyy-mm-dd>-p<n>.md` is one phase:

- the phase scope and its trigger;
- the feature list with stable `F<n>` IDs, priority, and status;
- per feature: what it does, its behavior, states (empty, loading, error), and
  failure paths;
- the phase flow and the hand-offs it touches;
- the open questions and `[ASSUMPTION]` tags for this phase.

`docs/prd/archive/` holds superseded phase documents with a redirect `README.md`.

## Procedure

1. Detect the intent: open a phase, update the current phase, or validate.
2. Before phase 1, run the one-time questioning: customer, problem, stakes,
   form factor, alternatives, and what would kill the concept. Record the
   answers in the overview and tag every inference `[ASSUMPTION]`. This step
   replaces the deleted product-brief and PR/FAQ flows; there is no separate
   document.
3. Open a phase only when the trigger holds. Name it, scaffold the overview and
   the phase from `templates/prd/`, and repeat the paths.
4. Fill the overview: framework, phase table, change comparison, business flow.
5. Fill the phase: feature IDs, behavior, states, failure paths, flow.
6. Trace: every feature has an `F<n>` ID and a behavior; every behavior that
   needs verification will get a Spec through `osp-spec`; every technical
   constraint goes to the TRD or an ADR.
7. Review: self-check against the structure; for T-large hand it to
   `osp-doc-review`. Fix or defer every Blocker/High with an owner.
8. Freeze the phase when the next one opens, archive the superseded one, and
   keep the overview current.

## Outputs

- `docs/prd/index.md` and `docs/prd/<yyyy-mm-dd>-p<n>.md`.
- The worklog entry and the links the Specs trace to.

## Gates

- A new phase has a recorded trigger; the overview table lists it.
- Every phase feature has an `F<n>` ID, behavior, states, and failure paths.
- The change comparison is current; no technical choice sits in the PRD.
- `osp-doc-review` returned no open Blocker or High for T-large work.

## Failure and stop rules

- No trigger for a new phase: update the current phase instead.
- A technical decision inside the PRD: route it to the TRD or an ADR.
- A second overview or a parallel phase file: stop; one overview, one file per
  phase.

## Done and evidence

Show the overview and phase paths, the phase table, the feature IDs, the
`[ASSUMPTION]` list, and the review verdict.

## Boundaries

- No technical requirements (TRD), architecture (SAD), acceptance criteria
  (Spec), UX method or visual rules, or a separate brief/PRFAQ document.
- No Plan document; sequencing belongs to the board and the Spec.
