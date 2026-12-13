---
name: osp-build
description: '[Design & refactoring] Turn a Spec into verified code in small steps with test-driven development (red, green, one vertical slice), including multi-ticket frontiers and end-to-end test generation; stop at built/review. Not for acceptance.'
---

# OSP Build

Turn a Spec into verified code in small steps, test-first, with review; handle multi-ticket frontiers and stop at built/review.

## Trigger

- Turn a Spec into verified code in small steps with test-driven development (red, green, one vertical slice); handle multi-ticket frontiers and end-to-end test generation
- Not for acceptance.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-build.md` |
| implement-spec | `references/osp-implement-spec.md` |
| qa-generate-e2e-tests | `references/osp-qa-generate-e2e-tests.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-build.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-build.md`; never self-accept.

## References

- Full contract: `references/osp-build.md`
- TDD test contract: `references/osp-tdd.md`
- Execution discipline: `references/execution-discipline.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
- implement-spec: `references/osp-implement-spec.md`
- qa-generate-e2e-tests: `references/osp-qa-generate-e2e-tests.md`
