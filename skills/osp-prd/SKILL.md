---
name: osp-prd
description: '[Requirements & product] Maintain the PRD: a living overview with the phase table, plus one frozen document per phase, opened only for a new feature or a major change. Not for technical requirements, architecture, or implementation specs.'
---

# PRD (OSP)

Maintain the PRD: a living overview with the phase table, plus one frozen document per phase, opened only for a new feature or a major change.

## Trigger

- Problem definition is complete (the repeat is confirmed): write or update the
  PRD overview and the phase document.
- Open a new phase for a new feature or major change; update the current phase
  while it is open; or validate the baseline without editing it.
- A T-small fix keeps its small Spec as the requirement artifact and skips this
  step; it touches the PRD only when the work changes product scope.
- Not for technical requirements, architecture, or implementation specs.

## Procedure

1. Detect the intent: open a phase, update the current phase, or validate.
2. Read the inputs: the client's words and research notes under `docs/research/`;
   the existing overview, the current phase document, and the previous phase;
   the feature IDs that Specs and the board already reference.
3. Before phase 1, run the one-time questioning: customer, problem, stakes,
   form factor, alternatives, and what would kill the concept. Record the
   answers in the overview and tag every inference `[ASSUMPTION]`. There is no
   separate brief/PRFAQ document.
4. Open a phase only when the trigger holds; name it, scaffold the overview and
   phase from `templates/prd/`, and repeat the paths.
5. Fill the living overview `docs/prd/index.md`: the product in one paragraph,
   its users and problem; the grouped functional framework; the phase table
   (phase, date, scope, status); the change comparison; the business flow
   (Mermaid allowed); open questions with an owner and a revisit condition.
6. Fill the phase document `docs/prd/<yyyy-mm-dd>-p<n>.md`: the phase scope and
   trigger; the feature list with stable `F<n>` IDs, priority, and status; per
   feature what it does, its behavior, states (empty, loading, error), and
   failure paths; the phase flow and hand-offs; open questions and
   `[ASSUMPTION]` tags.
7. Keep superseded phase documents in `docs/prd/archive/` with a redirect
   `README.md`.
8. Trace: every feature has an `F<n>` ID and behavior; every behavior needing
   verification gets a Spec through `osp-spec`; every technical constraint goes
   to the TRD or an ADR.
9. Review: self-check against the structure; for T-large hand it to
   `osp-doc-review` and fix or defer every Blocker/High with an owner.
10. Freeze the phase when the next one opens, archive the superseded one, and
    keep the overview current.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Document-system rules for PRD types and containers: `../osp-workflow/doc-system.md`.
- Outputs: `docs/prd/index.md` and the phase document; the worklog entry and
  the links the Specs trace to.
- A new phase has a recorded trigger and the overview table lists it; every
  phase feature has an `F<n>` ID, behavior, states, and failure paths.
- The change comparison is current; no technical choice sits in the PRD;
  `osp-doc-review` returned no open Blocker or High for T-large work.
- Done evidence: overview and phase paths, the phase table, the feature IDs,
  the `[ASSUMPTION]` list, and the review verdict.

## Stop

- No trigger for a new phase: update the current phase instead.
- A technical decision inside the PRD: route it to the TRD or an ADR.
- A second overview or a parallel phase file: stop; one overview, one file per
  phase.
- No technical requirements (TRD), architecture (SAD), acceptance criteria
  (Spec), UX method or visual rules, or a separate brief/PRFAQ document.
- No Plan document; sequencing belongs to the board and the Spec.
- Never self-accept.
