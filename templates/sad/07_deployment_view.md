---
type: sad
version: <version>
applies_to: <version>
---

<!-- Template: arc42 §7 | Word budget: aim <= 600 words; Mermaid allowed. -->

# 07 Deployment View

> Up: [index.md](index.md) · Previous: [06 Runtime view](06_runtime_view.md) · Next: [08 Crosscutting concepts](08_crosscutting_concepts.md)

## Infrastructure level 1

```mermaid
flowchart TB
    subgraph Machine[<host>]
        App[<application>]
        Store[<files / local state>]
    end
    App --> Store
```

| Building block | Deployment unit | Notes |
|---|---|---|
| <block> | <unit> | <constraint> |

## Infrastructure level 2

### <Element>

<Diagram and explanation.>

## Installation

1. <Step>
2. <Step>

## Release procedure

1. Bump the version sources.
2. Update the SAD version pair.
3. Run the SAD check.
4. Run tests and the docs index check.
5. Build and install the package.

## Upgrade and rollback

- <How to upgrade>
- <How to roll back>

## Security and trust boundaries

- <Trust boundary and secret handling>
