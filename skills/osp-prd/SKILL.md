---
name: osp-prd
description: '[Requirements & product] Maintain the PRD: a living overview with the phase table, plus one frozen document per phase, opened only for a new feature or a major change. Not for technical requirements, architecture, or implementation specs.'
---

# PRD (OSP)

A living overview with the phase table, plus one frozen document per phase.

## Trigger

- The repeat is confirmed: write or update the overview and phase document.
- Open a phase for a new feature or major change; update the open phase; or
  validate the baseline without editing it.
- A T-small fix keeps its small Spec as the requirement artifact; it touches
  the PRD only when product scope changes.
- Not for technical requirements, architecture, or implementation specs.

## Procedure

1. Detect the intent: open a phase, update, or validate.
2. Read the client's words and `docs/research/` notes; the overview, current
   and previous phase documents; the feature IDs Specs and the board use.
3. Before phase 1, run the one-time questioning: customer, problem, stakes,
   form factor, alternatives, what would kill the concept. Record answers in
   the overview; tag inferences `[ASSUMPTION]`. No separate brief/PRFAQ.
4. Open a phase only when the trigger holds; scaffold overview and phase
   from `templates/prd/`; repeat the paths.
5. Living overview `docs/prd/index.md`: product paragraph, users and problem;
   grouped functional framework; phase table (phase, date, scope, status);
   change comparison; business flow (Mermaid allowed); open questions with
   owner and revisit condition.
6. Phase document `docs/prd/<yyyy-mm-dd>-p<n>.md`: scope and trigger; feature
   list with stable `F<n>` IDs, priority, status; per feature behavior,
   states (empty, loading, error), failure paths; phase flow and hand-offs;
   open questions and `[ASSUMPTION]` tags.
7. Superseded phase documents go to `docs/prd/archive/` with a redirect
   `README.md`.
8. Trace: every behavior needing verification gets a Spec via `osp-spec`;
   technical constraints go to the TRD or an ADR.
9. Self-check the structure; T-large goes to `osp-doc-review` — every
   Blocker/High fixed or deferred with an owner.
10. Freeze the phase when the next opens; keep the overview current.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Document-system contract: `../osp-workflow/doc-system.md`.
- A new phase has a recorded trigger and a table row; every phase feature
  has an `F<n>` ID, behavior, states, failure paths; the change comparison is
  current; no technical choice sits in the PRD.
- Done evidence: overview and phase paths, phase table, feature IDs,
  `[ASSUMPTION]` list, review verdict, worklog entry.

## Stop

- No trigger for a new phase: update the current one.
- A technical decision inside the PRD: route to the TRD or an ADR.
- One overview, one file per phase; no parallel phase file.
- No TRD, SAD, Spec, UX rules, brief/PRFAQ, or Plan document; sequencing
  belongs to the board and the Spec.
- Never self-accept.