---
name: osp-doc-review
description: '[Testing & quality] Review the durable documents in scope as a system for cross-document consistency, internal contradiction, doc-code conflict, stale references, and coverage gaps. Not for code review, security audit, or document editing.'
---

# OSP Doc Review

Review the durable documents in scope as one system, before a decision and after
write-back.

## Trigger

- Before the architecture decision, after propagation, or on client request.
- Not for code review, a security audit, or document editing.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-doc-review.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.

## Stop

- Stop at the boundary defined in `references/osp-doc-review.md`; never self-accept.

## References

- Document-system contract: `../osp-workflow/doc-system.md`
