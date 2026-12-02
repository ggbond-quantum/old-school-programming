---
id: prd-<yyyy-mm-dd>-<title-slug>-index
type: prd
work_item: <K<n>>
status: draft
supersedes: null
owner: <role-id>
created: <yyyy-mm-dd>
---

<!--
Template: PRD index | Word budget: aim <= 150 words.
Naming: docs/prd/<yyyy-mm-dd>-<title>/ — one directory per PRD; each section is its own file
(so roles load only what they need, and no single file becomes a wall of text).
-->

# PRD: <title>

- Date: <yyyy-mm-dd>
- Status: draft | review | accepted

## Sections

- [business.md](business.md) — problem, goals, business flow, success metrics
- [features.md](features.md) — feature list, per-feature flow and description
- [user-flows.md](user-flows.md) — personas, scenarios, operation flows, prototype notes
- [roadmap.md](roadmap.md) — priority matrix, milestones
- [structure.md](structure.md) — product structure, information architecture

## Reading guide (load only what your role needs)

- Requirement analyst → business.md + features.md
- UX / flows → user-flows.md
- Engineer → features.md (flows) + the project TRD conventions
- Reviewer → roadmap.md (priority) + the active Spec
