---
type: sad
version: <version>
applies_to: <version>
---

<!-- Template: SAD data/state view | Word budget: aim <= 700 words. -->

# Views — Data and State

> Up: [../index.md](../index.md)

This view is the entry point for the data/state model and the future home of
data-flow views.

## Truth hierarchy

| Layer | File | Answers | On conflict |
|---|---|---|---|
| 1 | <layer> | <question> | <rule> |
| 2 | <layer> | <question> | <rule> |

## Directory layout

```text
<repo>/
├─ docs/          # durable documents
├─ .osp/          # runtime state
└─ <other>/
```

## File contracts

### <File>

<Format, writer, persistence, and invariants.>

## Write ownership and concurrency

| File | Writer | Lock |
|---|---|---|
| <file> | <writer> | <lock> |

## Rebuild rules

| File | Rebuildable? | How |
|---|---|---|
| <file> | yes / no | <how> |

## State lifecycles

```text
<state machine>
```
