---
name: osp-wizard
description: '[Process & team] Generate an interactive wizard for human-only steps such as credentials, CI, or migrations.'
---

# OSP Wizard

Generate an interactive wizard for human-only steps such as credentials, CI, or migrations.

## Trigger

- Generate an interactive wizard for human-only steps such as credentials, CI, or migrations
- See Boundaries in the full contract.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-wizard.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-wizard.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-wizard.md`; never self-accept.

## References

- Full contract: `references/osp-wizard.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
