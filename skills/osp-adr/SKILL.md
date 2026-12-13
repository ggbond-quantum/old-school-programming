---
name: osp-adr
description: '[Design & refactoring] Write one ADR per non-obvious decision: context, the decision, the mandatory plain-language summary, alternatives, and consequences; supersede, never edit. Not for the SAD, a change TRD, or a Spec.'
---

# OSP ADR

One decision per file, frozen after acceptance.

## Trigger

- A one-way door, a contract change, or a non-obvious trade-off that the client
  must decide from the plain-language summary.
- Not for a reversible choice recorded in the worklog, design detail, or a
  change TRD.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-adr.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.

## Stop

- Stop at the boundary defined in `references/osp-adr.md`; never self-accept.

## References

- Document-system contract: `../osp-workflow/doc-system.md`
