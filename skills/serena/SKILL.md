---
name: serena
description: '[Design & refactoring] Optional read-only code intelligence: query symbols and references before reading files; fall back to grep. Not a workflow or gate.'
---

# Serena Code Intelligence

Optional read-only code intelligence: query symbols and references before reading files; fall back to grep. Not a workflow or gate.

## Trigger

- Optional read-only code intelligence: query symbols and references before reading files; fall back to grep. Not a workflow or gate
- Not a workflow or gate.

## Modes

| Mode | Reference |
|---|---|
| full | `references/serena.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/serena.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/serena.md`; never self-accept.

## References

- Full contract: `references/serena.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
