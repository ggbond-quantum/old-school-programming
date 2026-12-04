---
type: sad
version: <version>
applies_to: <version>
---

<!-- Template: arc42 §6 | Word budget: aim <= 1000 words; split scenarios. -->

# 06 Runtime View

> Up: [index.md](index.md) · Previous: [05 Building block view](05_building_block_view.md) · Next: [07 Deployment view](07_deployment_view.md)

## Scenario 1 — <name>

```mermaid
sequenceDiagram
    participant A as <actor>
    participant B as <block>
    A->>B: <request>
    B-->>A: <response>
```

<The notable interactions, state changes, and failure branches.>

## Scenario 2 — <name>

<Steps or a Mermaid diagram.>

## Failure and recovery

| Failure | First response | Owner |
|---|---|---|
| <failure> | <response> | <owner> |

## Related views

- State: [views/data-and-state.md](views/data-and-state.md)
- Gates: <link the gate view when it exists>
