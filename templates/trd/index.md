---
id: trd-<yyyy-mm-dd>-<title-slug>-index
type: trd
work_item: <K<n>>
status: draft
supersedes: null
owner: <role-id>
created: <yyyy-mm-dd>
---

<!--
Template: TRD index | Word budget: aim <= 150 words.
Naming: docs/trd/<yyyy-mm-dd>-<title>/ — one directory per TRD; sections are separate files.
-->

# TRD: <title>

- Date: <yyyy-mm-dd>
- Status: draft | active

## Sections

- [architecture.md](architecture.md) — tech choices, module map, key flows
- [conventions.md](conventions.md) — code-writing conventions: naming, formatting, prohibitions

## Reading guide (load only what your role needs)

- Engineer → conventions.md (before writing any code) + the active Spec
- Architect → architecture.md + relevant ADRs
- Reviewer → conventions.md (as the review baseline)
