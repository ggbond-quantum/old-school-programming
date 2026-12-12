---
id: prd-<yyyy-mm-dd>-<title>-index
type: prd
version: 0.1.0
applies_to: <software-version>
---

<!--
Template: PRD overview | Word budget: aim <= 400 words. Living: update in place,
one revision-history row per change. Phase documents live beside this file as
<yyyy-mm-dd>-p<n>.md and are frozen when the next phase opens.
-->

# PRD: <title>

## Product

<The product in one paragraph: what it is, for whom, and why it exists now.>

## Users and problem

<Who feels the problem, how they cope today, and what it costs them.>

## Functional framework

<What the product provides, grouped; each group names the feature IDs it owns.>

## Phase table

| Phase | Date | Scope in one line | Status |
|---|---|---|---|
| p1 | <yyyy-mm-dd> | <scope> | current / frozen |

## Change comparison

<What moved between the previous phase and this one. For the first phase:
"initial baseline; no previous phase".>

## Business flow

<The end-to-end flow a customer or operator experiences; Mermaid allowed.>

## Open questions

- <question> — owner: <role> — revisit when: <condition>

## Revision history

| Version | Date | Change summary | Source |
|---|---|---|---|
| 0.1.0 | <yyyy-mm-dd> | Overview created | <ADR or Spec> |
