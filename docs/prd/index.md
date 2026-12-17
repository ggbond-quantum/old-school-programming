---
id: prd-2026-12-06-old-school-programming-index
type: prd
version: 0.2.1
applies_to: 0.6.1
---

# Product Requirements Document — Old-School Programming (OSP)

- Status: living overview (current product intent, not a dated snapshot; update in place)
- Applies to: OSP 0.6.1
- Owner: `pm`; updates run through the `osp-prd` skill and add one revision-history row.

## Product

OSP is a file-based workflow framework that routes human attention only to
product, architecture, and algorithm decisions plus final acceptance, while
agent roles execute work items in small, evidence-gated steps that survive
across sessions.

## Users and problem

<The user or system problem OSP solves, in the product owner's words.>

The people are the human client, the Account Manager, the specialists (pm,
architect, algo-designer, builder), the workers (engineer, reviewer), and the
maintainer. Each persona's goal and attention budget still
need a product-level statement (open question below).

## Functional framework

- **Entry points** — `osp-triage` and the six routed workflows: feature, bug,
  experiment, architecture, algorithm, and mvp. A T-large Feature/Bug uses the
  refactor method internally.
- **Documents a user reads and writes** — the PRD overview and its phase
  documents, the SAD, ADRs, change TRDs, and Specs.
- **State a user can inspect** — `.osp/` board, tickets, triggers, and worklogs.
- **Feature IDs** — F1 one-bundle installation; F2 the six routed work types
  with durable documents and gates.

## Phase table

| Phase | Date | Scope in one line | Status |
|---|---|---|---|
| p1 | 2026-12-12 | First baseline: six routed work types and one-bundle installation | current |

## Change comparison

Initial baseline. The six-file PRD skeleton is archived under
[archive/2026-12-06-six-file/](archive/2026-12-06-six-file/README.md); the
phase model replaces it, so there is no previous phase to diff against.

## Business flow

Installing and running OSP:

1. The user picks a coding agent and a scope the host supports: user
   (machine-wide), or project where the host offers it.
2. The user runs that host's native install command from this repository; no
   marketplace listing is needed.
3. The user runs `/osp-init`, which records and validates `osp_root`, writes
   project state, and activates the hooks.
4. A work request enters through `osp-triage`, becomes one work item with one
   primary document, and moves through the type's gates.
5. The client accepts the result in one checkpoint; merge and write-back follow.

## Open questions

- The problem statement in the product owner's words — owner: `pm` — revisit
  when the product owner confirms it.
- The priority matrix and milestones — owner: `pm` — revisit when real dates
  exist; never invent them.
- Each persona's goal and attention budget in product terms — owner: `pm` —
  revisit with the first product review.

## Revision history

| Version | Date | Change summary | Source |
|---|---|---|---|
| 0.2.1 | 2026-12-17 | Persona roster: PM owns UI design details; engineer implements UI, game-engine operation, game-asset management, and 3D modeling (`ui-designer` removed) | ADR 2026-12-17-remove-ui-designer-role |
| 0.2.0 | 2026-12-12 | Phase model: this file becomes the living overview; the six-file skeleton is archived | Spec K111 / ADR 2026-12-12-document-system-type-skills |
| 0.1.2 | 2026-12-07 | Added one-bundle plugin installation to the feature list | Spec 2026-12-07-plugin-installation (K74) |
| 0.1.1 | 2026-12-06 | Added the seventh MVP workflow | ADR 2026-12-06-mvp-as-seventh-workflow |
| 0.1.0 | 2026-12-06 | Skeleton created from SAD 01/03/04 | ADR 2026-12-05-document-management-system |
