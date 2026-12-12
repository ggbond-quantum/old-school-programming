---
name: osp-architecture-scan
description: '[Design & refactoring] Scan the repository for boundaries, imports, data pipelines, schemas, and tests with file:line evidence and a receipt; full, impact, or greenfield modes. Not for design or code changes.'
---

# OSP Architecture Scan

Scan the repository for architecture evidence.

## Trigger

- Scan the repository for boundaries, imports, data pipelines, schemas, and tests with `file:line` evidence.
- Not for design or code changes.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-architecture-scan.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-architecture-scan.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-architecture-scan.md`; never self-accept.

## References

- Full contract: `references/osp-architecture-scan.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
