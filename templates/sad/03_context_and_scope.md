---
type: sad
version: <version>
applies_to: <version>
---

<!-- Template: arc42 §3 | Word budget: aim <= 500 words; Mermaid allowed. -->

# 03 Context and Scope

> Up: [index.md](index.md) · Previous: [02 Architecture constraints](02_architecture_constraints.md) · Next: [04 Solution strategy](04_solution_strategy.md)

## Business context

```mermaid
flowchart LR
    User[<user>] --> System[<system>]
    System --> External[<external system>]
```

| Party / system | Relationship | Boundary |
|---|---|---|
| <party> | <what it does with the system> | <what the system does not control> |

## Technical context

```mermaid
flowchart TB
    System[<system>] -->|<protocol/data>| External[<external system>]
```

### External interfaces

| Interface | Direction | Data | Contract |
|---|---|---|---|
| <interface> | in / out / in-out | <data> | <format or protocol> |

## Scope

**Inside:** <...>

**Outside:** <...>

## Context-level invariants

1. <A rule that must hold across the system boundary>
2. <A rule that must hold across the system boundary>
