---
name: osp-trd
description: '[Requirements & product] Write the change-level TRD only when a major technical route changes, one per phase, with only the chapters its scale includes. Not for the SAD, the Spec, or an ADR.'
---

# OSP TRD

The technical requirements for one change; it exists only when the technical
route changes.

## Trigger

- Problem definition is complete and the six dimensions show a **major**
  technical-route change: a new algorithm, a new interface or protocol, a new
  store or transport, or a change that invalidates an architecture assumption.
- Not for a routine change the Spec can constrain.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-trd.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-trd.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-trd.md`; never self-accept.

## References

- Full contract: `references/osp-trd.md`
- Document-system contract: `../osp-workflow/doc-system.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
