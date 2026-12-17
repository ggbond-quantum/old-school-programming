# Feature Refactor Lane — T-large

This route is loaded by `osp-feature` after triage. A T-large Feature runs the
shared T-large refactor lane (`../../osp-refactor/references/tlarge-lane.md`): stage
table, worker order, gates, and lane skills are owned there. This file adds
only the Feature deltas.

## Feature deltas

- Stage 2 is `osp-problem-definition`; item Spec + PRD (TRD when a major
  route change appears). A scope change returns to problem definition.
- UI-bearing target design: the PM runs the UI design frontier
  (`osp-problem-definition` -> grill -> repeat) and records confirmed details
  in the Spec `## UI design`; the baseline and behavior tickets cover the UI
  behavior, and the engineer implements UI, game-engine operation, game-asset
  management, and 3D modeling.
- The Feature's behavior lands last as one or more final behavior tickets
  (`osp-tickets`); structural batches stay behavior-preserving.
- No child Ks: one item branch (`feat/K<n>-<slug>`), one merge.
- When two or more viable targets remain at target design, the worker lead
  proposes a roundtable (`../../osp-workflow/roundtable.md`); the user decides,
  and it is never a gate.

## T-large refactor lane gates

Shared evidence chain, lane skills (`osp-refactor`, `osp-doc-review`,
`osp-propagate`, `osp-integrated-acceptance`, `osp_sad_check.py`), order, and
gates: `../../osp-refactor/references/tlarge-lane.md`. Feature-specific:
one-writer target design, behavior-ticket review, and client acceptance of the
target and the result.

## Route checklist

- [ ] The stage 2 requirement commit exists; the item Spec holds the behavior
      contract and acceptance criteria.
- [ ] `## Refactor brief` (12 dimensions, `file:line`, Serena path or fallback)
      exists before target design; the designer choice or waiver is recorded.
- [ ] A UI-bearing target records the confirmed UI design details in the Spec
      `## UI design`, covered by the baseline and behavior tickets.
- [ ] The baseline is green before the first structural batch and after every
      ticket; the client decided the one-way target; no child Ks or per-batch
      merge.

## Refs

- Entry: `../SKILL.md`
- Shared lane: `../../osp-refactor/references/tlarge-lane.md`
- Size rubric: `../../osp-triage/triage.md`
- Decomposition: `../../osp-tickets/SKILL.md`
- Attention tickets: `/osp-attention`
