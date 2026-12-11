---
name: osp-init
description: '[Process & team] Initialize or reconfigure OSP: state, integrity, bootstrap contract, project context, and role customization.'
---

# OSP Init

Initialize or reconfigure OSP: state, integrity, bootstrap contract, project context, and role customization.

## Trigger

- Initialize or reconfigure OSP: state, integrity, bootstrap contract, project context, and role customization
- See Boundaries in the full contract.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-init.md` |
| bootstrap | `references/osp-bootstrap.md` |
| customize | `references/osp-customize.md` |
| project-context | `references/osp-project-context.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-init.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-init.md`; never self-accept.

## References

- Full contract: `references/osp-init.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
- bootstrap: `references/osp-bootstrap.md`
- customize: `references/osp-customize.md`
- project-context: `references/osp-project-context.md`
