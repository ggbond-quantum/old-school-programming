---
name: osp-architecture
description: '[Design & refactoring] Review architecture diagrams (C4, UML, deployment, sequence, data, topology) against a 12-dimension rubric and return concrete improvements. Teaching review; stop when no diagram is provided. Not a decision workflow.'
---

# OSP Architecture

Review architecture diagrams against a 12-dimension rubric and return concrete
improvements. Teaching review only.

## Trigger

- The client supplies one or more architecture diagrams and asks for a review.
- The architect role is invoked to critique a proposed architecture before it
  becomes a decision.
- Not a decision workflow, not a code change, and not a repository audit.

## Modes

| Mode | Reference |
|---|---|
| review | `references/osp-architecture.md` |

## Gates

- Input gate: at least one readable diagram. Prose alone is not a diagram; stop
  and ask for an image or Mermaid/PlantUML/C4 source.
- Evidence gate: every finding cites a diagram element. No repository reads and
  no invented context.
- Client-facing language follows `../osp-workflow/teaching.md`.

## Stop

- Stop at the input gate; never review a diagram that is not there.
- Stop before ADR/decision work, file writes, or code changes.

## References

- Review contract: `references/osp-architecture.md`
- Diagram types: `references/diagram-types.md`
- 12-dimension rubric: `references/rubric.md`
