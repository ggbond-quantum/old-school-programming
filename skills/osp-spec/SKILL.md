---
name: osp-spec
description: '[Design & refactoring] Write the implementation spec for engineer or ui-designer: scope, acceptance criteria with evidence, technical refs, and non-goals. Replaces the retired Plan document type. Not for product intent, a TRD, or an ADR.'
---

# OSP Spec

The implementation spec a builder works from; the durable acceptance record of
one outcome.

## Trigger

- Before implementation starts, one Spec per outcome or work item.
- Not for product intent, a technical-route decision, or an architecture
  decision.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-spec.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-spec.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-spec.md`; never self-accept.

## References

- Full contract: `references/osp-spec.md`
- Document-system contract: `../osp-workflow/doc-system.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
