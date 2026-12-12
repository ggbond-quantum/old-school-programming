---
id: prd-<yyyy-mm-dd>-p<n>
type: prd
work_item: <K<n>>
status: draft
owner: pm
created: <yyyy-mm-dd>
---

<!--
Template: PRD phase | Word budget: aim <= 800 words. One file per phase, named
<yyyy-mm-dd>-p<n>.md. Editable while current; frozen when the next phase opens.
-->

# Phase <n> — <name>

## Scope and trigger

<The new feature or major change that opens this phase; what is in and out.>

## Feature list

| ID | Feature | Priority | Status |
|---|---|---|---|
| F1 | <name> | P0/P1/P2 | draft/active/done |

## Per-feature behavior

### F1 — <name>

- What it does: <one paragraph>
- States: empty / loading / error / success
- Failure paths: <what happens on failure, and the recovery>

## Phase flow

<The flows this phase adds or changes, with a named protagonist and a real
sequence; Mermaid allowed.>

## Open questions and assumptions

- <question or [ASSUMPTION]> — owner: <role> — revisit when: <condition>
