---
name: osp-trd
description: '[Requirements & product] Write the change-level TRD only when a major technical route changes, one per phase, with only the chapters its scale includes. Not for the SAD, the Spec, or an ADR.'
---

# OSP TRD

The technical requirements for one change; it exists only when the technical
route changes.

## Trigger

- A change introduces or replaces a technical route: a new algorithm, a new
  interface or protocol, a new store or transport, or a new runtime dependency.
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
