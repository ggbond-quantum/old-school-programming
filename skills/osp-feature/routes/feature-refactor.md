# Feature Refactor Lane — T-large

This route is loaded by `osp-feature` after triage. A T-large Feature runs the
shared T-large refactor lane (`../../osp-refactor/references/tlarge-lane.md`): stage
table, worker order, gates, and lane skills are owned there. This file adds
only the Feature deltas.

## Feature deltas

- Stage 2 is `osp-problem-definition`; parent Spec + PRD (TRD when a major
  route change appears). A scope change returns to problem definition.
- The Feature's behavior lands last as one or more final behavior tickets
  (`osp-tickets`); structural batches stay behavior-preserving.
- No child Ks: one parent branch (`feat/K<n>-<slug>`), one merge.
- When two or more viable targets remain at target design, the worker lead
  proposes a roundtable (`../../osp-workflow/roundtable.md`); the user decides,
  and it is never a gate.

## T-large refactor lane gates

Feature and Bug share the evidence chain and lane skills in
`../../osp-refactor/references/tlarge-lane.md`: `osp-refactor` discovery,
`osp-doc-review` before the target decision and after propagation,
`osp-propagate` writeback, `osp-integrated-acceptance` refactor mode, and
`osp_sad_check.py` when the SAD version pair moves. Feature-specific gates are
the one-writer target design, the behavior-ticket review, and client
acceptance of the target and the result.

## Route checklist

- [ ] The stage 2 requirement commit exists; the parent Spec holds the behavior
      contract and acceptance criteria.
- [ ] `## Refactor brief` (12 dimensions, `file:line`, Serena path or fallback)
      exists before target design; the designer choice or waiver is recorded.
- [ ] The baseline is green before the first structural batch and after every
      ticket; the client decided the one-way target; no child Ks or per-batch
      merge.

## Refs

- Entry: `../SKILL.md`
- Shared lane: `../../osp-refactor/references/tlarge-lane.md`
- Size rubric: `../../osp-triage/triage.md`
- Decomposition: `../../osp-tickets/SKILL.md`
- Attention tickets: `/osp-attention`
