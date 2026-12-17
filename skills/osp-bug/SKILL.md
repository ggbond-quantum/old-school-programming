---
name: osp-bug
description: '[Testing & quality] Run a Bug work item: frame the defect, reproduce it, fix it smallest-change-first, and record evidence. Not for features or architecture.'
---

# OSP Bug

The delivery/evidence workflow for existing behavior that is wrong.

## Trigger

- Run a Bug work item: frame the defect, reproduce it, fix it
  smallest-change-first, and record evidence.
- Not for features or architecture.
- Bug is one of the four type workflows.

## Procedure

1. Entry: run `/osp-triage` (type `bug`, severity P0/P1/P2, `--parent` for a
   child) to create `K<n>` and move it to `doing`; choose the lane with the Bug
   rubric in `../osp-triage/triage.md`. The route stage table owns the
   lifecycle.
2. T-small/T-medium use `routes/bug-agile.md`; T-large uses
   `routes/bug-refactor.md`. Lane documents and client confirmations live in
   the route files and the Bug tiers in `../osp-workflow/doc-system.md`.
3. A T-large Bug keeps the Bug type; the one-item/no-child-K contract and
   fix-last batching live in `routes/bug-refactor.md`.
4. Framing: `osp-bug-framing` records the defect framing; the client confirms
   per `routes/bug-agile.md`. No recorded failure signature returns to problem
   definition or triage as a Feature.
5. RED, root-cause, and GREEN steps follow the `osp-build` Bug mode
   (`../osp-build/references/implement-bug.md`); test quality:
   `../osp-build/references/tdd.md`; gates: the lane stage tables.
6. Child handoffs (`## Child handoffs`): a Bug child stays `blocked` with a
   wake condition and closes after the child. A non-deterministic failure
   creates a diagnostic Experiment child (`osp-experiment`, `--parent K<bug>`),
   capped at T-medium. A scope change creates a Feature child; the Bug type
   never changes in place. A derived defect is a new Bug linked `informed_by`;
   a duplicate closes with `duplicate-of K<n>`. Details: `routes/bug-agile.md`.
7. P0 containment (Bug): with the mainline already red, a containment revert
   or fix-forward merge skips RED for the revert itself; re-landing requires
   RED -> GREEN, and review and acceptance are never skipped. This merge is
   the only exception to "one merge per parent" and counts against the
   T-large budget (3-4 touches).
8. T-large lane skills (`osp-refactor`, `osp-doc-review`, `osp-propagate`,
   `osp-integrated-acceptance` baseline mode) and gates:
   `routes/bug-refactor.md`.

## Recipes

| Recipe | Read when |
|---|---|
| `routes/bug-agile.md` | T-small or T-medium lane |
| `routes/bug-refactor.md` | T-large lane and its lane gates |
| `../osp-bug-framing/SKILL.md` | Bug framing method |
| `../osp-build/references/tdd.md` | RED/GREEN method |
| `../osp-refactor/SKILL.md` | Refactor brief and behavior baseline method |
| `../osp-problem-definition/SKILL.md` | expectation contested or scope ambiguous |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Entry gate: a recorded failure signature is required; no signature means it
  is not a Bug. RED, root-cause, GREEN, and T-large gates: Procedure and the
  route files.
- Review and commit: the Bug review matrix in `../osp-workflow/review.md`; the
  worker lead commits the batch only after the reviewer's verdict.

## Stop

- No Bug without a recorded failure signature. No product feature work; use
  `osp-feature`.
- No experiment design inside the Bug; create an Experiment child.
- No `done` before review, merge, and acceptance. Never self-accept.