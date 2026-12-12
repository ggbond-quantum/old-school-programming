---
name: osp-build
description: '[Design & refactoring] Turn a Spec into verified code in small steps, test-first, with review; handle multi-ticket frontiers and stop at built/review. Not for acceptance.'
---

# OSP Build

Turn a Spec into verified code in small steps, test-first, with review; handle multi-ticket frontiers and stop at built/review.

## Trigger

- Turn a Spec into verified code in small steps, test-first, with review; handle multi-ticket frontiers and stop at built/review
- Not for acceptance.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-build.md` |
| implement-spec | `references/osp-implement-spec.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-build.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-build.md`; never self-accept.

## References

- Full contract: `references/osp-build.md`
- Execution discipline: `references/execution-discipline.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
- implement-spec: `references/osp-implement-spec.md`
