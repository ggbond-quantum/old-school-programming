---
name: osp-architecture
description: '[Design & refactoring] Run an Architecture work item: scan decisions, produce the spine, invariants, NFR coverage, boundaries, and ADRs. Not for module design or code changes.'
---

# OSP Architecture

Run an Architecture work item: scan decisions, produce the spine, invariants, NFR coverage, boundaries, and ADRs.

## Trigger

- Run an Architecture work item: scan decisions, produce the spine, invariants, NFR coverage, boundaries, and ADRs
- Not for module design or code changes.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-architecture.md` |
| architecture-design | `references/osp-architecture-design.md` |
| architecture-scan | `references/osp-architecture-scan.md` |
| route: architecture-decision | `routes/architecture-decision.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-architecture.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-architecture.md`; never self-accept.

## References

- Full contract: `references/osp-architecture.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
- Teaching and explanation rules: `../osp-workflow/teaching.md`
- architecture-design: `references/osp-architecture-design.md`
- architecture-scan: `references/osp-architecture-scan.md`
- route: architecture-decision: `routes/architecture-decision.md`
