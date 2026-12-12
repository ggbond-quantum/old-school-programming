---
name: osp-code-review
description: '[Testing & quality] Review code with independent lenses and verify findings before they reach the producer. Not for architecture review or security audits.'
---

# OSP Code Review

Review code with independent lenses and verify findings before they reach the
producer.

## Trigger

- Review code with independent lenses and verify findings before they reach the
  producer.
- Not for architecture review or security audits.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-code-review.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-code-review.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-code-review.md`; never self-accept.

## References

- Full contract: `references/osp-code-review.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
