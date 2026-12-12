---
name: osp-refactor
description: '[Design & refactoring] Clarify and execute a behavior-preserving refactor inside a T-large Feature or Bug: a 12-dimension Refactor brief, characterization tests, and small test-driven batches. Not a work type or standalone item.'
---

# OSP Refactor

Clarify and execute a behavior-preserving refactor inside a T-large Feature or Bug.

## Trigger

- Clarify and execute refactor content inside a T-large Feature or Bug.
- Not a work type or standalone item.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-refactor.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-refactor.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at a behavior change; hand it to the Feature/Bug final behavior batch.

## References

- Full contract: `references/osp-refactor.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
- Feature lane: `../osp-feature/routes/feature-refactor.md`
- Bug lane: `../osp-bug/routes/bug-refactor.md`
- Baseline: `../osp-integrated-acceptance/references/osp-baseline.md`
- Code intelligence: `../serena/SKILL.md` (optional; fallback file reads + grep)
- Code review: `../osp-code-review/SKILL.md`
