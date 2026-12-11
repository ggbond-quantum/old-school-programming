---
name: osp-arm
description: '[Process & team] Switch the OSP enforcement mode and boundary configuration (OBSERVING/ARMED, files scope, deps/hash policies); confirm each change.'
---

# OSP Arm

Switch the OSP enforcement mode and boundary configuration (OBSERVING/ARMED, files scope, deps/hash policies); confirm each change.

## Trigger

- Switch the OSP enforcement mode and boundary configuration (OBSERVING/ARMED, files scope, deps/hash policies); confirm each change
- See Boundaries in the full contract.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-arm.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-arm.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-arm.md`; never self-accept.

## References

- Full contract: `references/osp-arm.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
