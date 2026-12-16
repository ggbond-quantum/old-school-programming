# Bug Refactor Lane — T-large

This route is loaded by `osp-bug` after triage. A T-large Bug runs the shared
T-large refactor lane (`../../osp-refactor/references/tlarge-lane.md`): stage table,
worker order, gates, and lane skills are owned there. This file adds only the
Bug deltas.

## Bug deltas

- Stage 2 is `osp-bug-framing`; the parent Bug Spec comes from
  `templates/spec/bug-spec.md` and is the requirement commit.
- `## Behavior baseline` marks the known defect path; structural batches keep
  the baseline green except that path.
- Fix tickets land last and are reviewed as behavior changes; a single-root-cause
  fix stays one batch; the regressions stay.
- P0 containment: the containment revert/fix-forward exception and the
  re-landing rule are owned by `../SKILL.md` ("P0 containment (Bug)").
- New user-visible behavior is a `Feature child` (`parent=K<bug>`, `blocked_by`
  the scope-change framing decision), not a child Bug. A root cause that
  reveals a different invariant or module boundary returns to target design.
- `No child Ks`: one parent Spec, one parent branch (`fix/K<n>-<slug>`), one
  merge.

## T-large refactor lane gates

Bug and Feature share the evidence chain and lane skills in
`../../osp-refactor/references/tlarge-lane.md`: `osp-refactor` discovery,
`osp-doc-review` before the target decision and after propagation,
`osp-propagate` writeback, `osp-integrated-acceptance` refactor mode, and
`osp_sad_check.py` when the SAD version pair moves. Bug-specific gates are the
marked defect path in the baseline, fix-ticket RED/root-cause/GREEN, and P0
containment before the normal lane resumes. Structural batches keep the
baseline green except the marked defect path.

## Route checklist

- [ ] The parent Bug Spec requirement commit exists; the expectation source is
  recorded.
- [ ] `## Refactor brief` impact analysis (12 dimensions, `file:line`, Serena
  path or fallback) exists before target design; the designer choice or
  waiver is recorded.
- [ ] The baseline marks the defect path; each fix ticket has RED, root cause,
  GREEN, and the retained regression; one merge+accept ticket, no child Ks.

## Refs

- Entry: `../SKILL.md`
- Shared lane: `../../osp-refactor/references/tlarge-lane.md`
- Size rubric: `../../osp-triage/triage.md`
- Decomposition: `../../osp-tickets/SKILL.md`
- Attention tickets: `/osp-attention`
