---
type: sad
version: <version>
applies_to: <version>
---

<!-- Template: arc42 §9 | Word budget: aim <= 600 words plus the tables. -->

# 09 Architecture Decisions

> Up: [index.md](index.md) · Previous: [08 Crosscutting concepts](08_crosscutting_concepts.md) · Next: [10 Quality requirements](10_quality_requirements.md)

## Conflict rule

The latest accepted architecture decision wins. The SAD is a synthesis, not a
decision source; a SAD text edit alone cannot override an ADR or a decision-log
entry. Resolve `supersedes` to the tail of the chain.

## Decision log

| Date | Decision | Record | Status | Supersedes |
|---|---|---|---|---|
| <date> | <decision> | `docs/adr/<date>-<title>.md` | accepted | <path or —> |

## ADR index

| ADR | Status |
|---|---|
| <title> — `docs/adr/<date>-<title>.md` | <status> |

## How to add a decision

1. Write the ADR first; state context, decision, alternatives, and consequences.
2. Get human acceptance; set `status: accepted`.
3. Update the affected SAD views and this log in the same work item.
4. Rebuild the docs index; run the SAD check if the version moved.
