---
name: osp-bug
description: '[Testing & quality] Run a Bug work item: frame the defect, reproduce it, fix it smallest-change-first, and record evidence. Not for features or architecture.'
---

# OSP Bug

The delivery/evidence workflow for existing behavior that is wrong.

## Trigger

- Run a Bug work item: frame the defect, reproduce it, fix it smallest-change-first, and record evidence
- Not for features or architecture.
- Bug is one of the four type workflows.

## Procedure

1. Entry: run `/osp-triage` to record type `bug`, severity (P0/P1/P2), family, size, decision class, attention budget, links, capabilities, and `--parent` when the item is a child; create `K<n>` and move it to `doing`. Use the Bug rubric in `../osp-triage/triage.md` to choose the lane. Lifecycle: intake -> framing -> RED reproduce -> fix -> GREEN regression -> review -> accept -> writeback -> close.
2. Size route: T-small and T-medium use `routes/bug-agile.md`; T-large uses `routes/bug-refactor.md`. Lane documents, client confirmations, and stage facts live in the route files and the Bug document tiers in `../osp-workflow/doc-system.md`.
3. A T-large Bug uses the refactor method without switching type; the one-parent/no-child-K contract and fix-last batching live in `routes/bug-refactor.md`.
4. Framing: `osp-bug-framing` records the defect framing and the client confirms per the lane rules in `routes/bug-agile.md`; an item with no recorded failure signature returns to problem definition or triage as a Feature.
5. RED, root-cause, and GREEN gates follow the `osp-build` TDD loop (`../osp-build/references/tdd.md`) and the lane stage tables.
6. Child handoffs (`## Child handoffs`): a Bug child keeps the Bug `blocked` with a wake condition and closes after the child. A non-deterministic failure creates a diagnostic Experiment child (`osp-experiment`, `--parent K<bug>`), capped at T-medium; a T-large diagnosis re-grades the Bug to its refactor lane. A scope change creates a Feature child and the Bug type never changes in place; a derived defect is a new Bug linked `informed_by`; a duplicate closes with `duplicate-of K<n>`. Link and blocking details live in `routes/bug-agile.md`.
7. P0 containment (Bug): when the mainline is already red, a containment revert or fix-forward merge is allowed without RED for the revert itself. Re-landing the fix requires RED -> GREEN; review and acceptance are never skipped. The containment merge is the only exception to "one merge per parent" and counts against the T-large budget (3-4 touches with containment).
8. T-large gates and lane skills (`osp-refactor`, `osp-doc-review`, `osp-propagate`, `osp-integrated-acceptance` baseline mode): `routes/bug-refactor.md` ("T-large refactor lane gates").

## Recipes

| Recipe | Read when |
|---|---|
| `routes/bug-agile.md` | T-small or T-medium lane |
| `routes/bug-refactor.md` | T-large lane and "T-large refactor lane gates" |
| `../osp-bug-framing/SKILL.md` | Bug framing method |
| `../osp-build/references/tdd.md` | RED/GREEN method |
| `../osp-refactor/SKILL.md` | T-large refactor brief and behavior baseline method |
| `../osp-problem-definition/SKILL.md` | expectation contested or scope ambiguous |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Entry gate: a recorded failure signature is required; no signature means it is not a Bug.
- RED, root-cause, GREEN, and T-large baseline/target/integrated-acceptance gates: Procedure and the route files.
- Review and commit: the Bug review matrix in `../osp-workflow/review.md`; the worker lead never signs the reviewer's evidence and commits the batch only after the verdict.

## Stop

- No Bug without a recorded failure signature.
- No product feature work; use `osp-feature`.
- No experiment design inside the Bug; create an Experiment child.
- No `done` before review, merge, and acceptance.
- Never self-accept.
