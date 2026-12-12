---
name: osp-architecture-design
description: '[Design & refactoring] Produce the architecture spine: paradigm, invariants, NFR coverage, component boundaries, and ADRs; the architect is the sole SAD/change-TRD writer. Not for module design or code.'
---

# OSP Architecture Design

Produce the architecture spine.

## Trigger

- Produce the architecture spine: paradigm, invariants, NFR coverage, component boundaries, and ADRs.
- Not for module design or code.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-architecture-design.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-architecture-design.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-architecture-design.md`; never self-accept.

## References

- Full contract: `references/osp-architecture-design.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
