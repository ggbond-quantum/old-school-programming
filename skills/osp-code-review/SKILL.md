---
name: osp-code-review
description: '[Testing & quality] Review code with independent lenses, verify findings, and respond to review findings with evidence. Not for architecture review or security audits.'
---

# OSP Code Review

Review code with independent lenses, verify findings, and respond to review findings with evidence.

## Trigger

- Review code with independent lenses, verify findings, and respond to review findings with evidence
- Not for architecture review or security audits.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-code-review.md` |
| receive-review | `references/osp-receive-review.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-code-review.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-code-review.md`; never self-accept.

## References

- Full contract: `references/osp-code-review.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
- receive-review: `references/osp-receive-review.md`
