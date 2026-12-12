---
name: osp-receive-review
description: '[Testing & quality] Respond to review findings with evidence: restate each finding, verify it, fix or refute it, and re-request review. Not for performing the review or editing the review record.'
---

# OSP Receive Review

Respond to review findings with evidence; the producing role runs it.

## Trigger

- A review verdict with findings arrives for work you produced.
- Not for performing the review, accepting your own work, or editing the
  reviewer's record.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-receive-review.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-receive-review.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-receive-review.md`; never self-accept.

## References

- Full contract: `references/osp-receive-review.md`
- Document-system contract: `../osp-workflow/doc-system.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
