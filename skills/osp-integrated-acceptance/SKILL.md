---
name: osp-integrated-acceptance
description: '[Testing & quality] Prove the integrated result and baselines: evidence table, full verification, acceptance checks, and the merge+accept ticket. Not for child acceptance or review.'
---

# OSP Integrated Acceptance

Prove the integrated result and baselines: evidence table, full verification, acceptance checks, and the merge+accept ticket.

## Trigger

- Prove the integrated result and baselines: evidence table, full verification, acceptance checks, and the merge+accept ticket
- Not for child acceptance or review.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-integrated-acceptance.md` |
| baseline | `references/osp-baseline.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-integrated-acceptance.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-integrated-acceptance.md`; never self-accept.

## References

- Full contract: `references/osp-integrated-acceptance.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
- baseline: `references/osp-baseline.md`
