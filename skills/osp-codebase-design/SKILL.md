---
name: osp-codebase-design
description: '[Design & refactoring] Design deep modules, domain models, and throwaway prototypes at clean seams. Not for the architecture spine or ADRs.'
---

# OSP Codebase Design

Design deep modules, domain models, and throwaway prototypes at clean seams.

## Trigger

- Design deep modules, domain models, and throwaway prototypes at clean seams
- Not for the architecture spine or ADRs.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-codebase-design.md` |
| domain-modeling | `references/osp-domain-modeling.md` |
| prototype | `references/osp-prototype.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-codebase-design.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-codebase-design.md`; never self-accept.

## References

- Full contract: `references/osp-codebase-design.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
- domain-modeling: `references/osp-domain-modeling.md`
- prototype: `references/osp-prototype.md`
