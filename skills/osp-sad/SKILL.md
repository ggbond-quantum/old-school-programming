---
name: osp-sad
description: '[Design & refactoring] Maintain the living SAD: the arc42 skeleton and views, the version pair tied to the software version, the decision log, and the revision history. Not for design methods, a change TRD, or an ADR.'
---

# OSP SAD

The living architecture document: the current architecture truth for this
software version.

## Trigger

- Create it at MVP bootstrap, or when the first architecture decision needs a
  home; update it in the architecture or algorithm design stage.
- Not for the design method itself, a change TRD, or an ADR.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-sad.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-sad.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-sad.md`; never self-accept.

## References

- Full contract: `references/osp-sad.md`
- Document-system contract: `../osp-workflow/doc-system.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
