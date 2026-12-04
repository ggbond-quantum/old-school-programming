---
type: sad
version: <version>
applies_to: <version>
---

<!-- Template: arc42 §5 | Word budget: aim <= 800 words; Mermaid allowed. -->

# 05 Building Block View

> Up: [index.md](index.md) · Previous: [04 Solution strategy](04_solution_strategy.md) · Next: [06 Runtime view](06_runtime_view.md)

## Whitebox overall system

```mermaid
flowchart TB
    subgraph A[<block A>]
        A1[<sub-block>]
    end
    subgraph B[<block B>]
        B1[<sub-block>]
    end
    A -->|interface| B
```

## Building blocks

### BB1 — <name>

- **Purpose:** <responsibility>
- **Location:** <directory or file>
- **Interface:** <contract>
- **Depends on:** <blocks or external systems>

### BB2 — <name>

- **Purpose:** <responsibility>
- **Location:** <directory or file>
- **Interface:** <contract>
- **Depends on:** <blocks or external systems>

## Important interfaces

| Interface | Contract | Consumer |
|---|---|---|
| <interface> | <format / protocol> | <block> |

## Invariants

1. <Invariant that must hold across the blocks>
2. <Invariant that must hold across the blocks>

## Related views

- State and data: [views/data-and-state.md](views/data-and-state.md)
- Runtime: [06 Runtime view](06_runtime_view.md)
