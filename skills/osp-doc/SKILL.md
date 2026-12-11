---
name: osp-doc
description: '[Process & team] Own the project documents through their lifecycle: decide when to write plan/ADR/Spec/PRD/TRD/SAD, scaffold from templates, sync the living SAD and PRD, propagate an accepted change into TRD links, SAD views, CONTEXT, README, module map, and docs index, and review durable documents for inconsistency, document-code conflict, stale references, and coverage gaps. Use when docs are needed, a change must be propagated, or the docs need review.'
---

# OSP Doc

## 1. When to write what (decision tree)

Decide from the work-item size tier set at triage:

| Tier | Documents to write |
|---|---|
| T-small | A small Spec only (a trivial fix may keep `.osp/plan.md` as its record). **No TRD by default** — write a quick single-file TRD only when the architecture impact overflows the Spec. |
| T-medium | Update the living PRD + the Spec; add a change TRD when the technical requirements are non-trivial. |
| T-large | Living PRD + SAD + TRD + ADR(s) + parent/child Specs. |

An `mvp` item uses the T-large set: the bootstrap SAD is created by
`osp-architecture-design` (bootstrap mode) from `templates/sad/`, and the
greenfield document order lives in `skills/osp-mvp/routes/mvp-greenfield.md`.
After the first version, the normal in-place update rules apply.

Then pick the document type by question:

- "What was decided and why?" → **ADR** (one per decision, never edited after acceptance; an Algorithm decision uses an Algorithm Note instead).
- "What must be true for acceptance?" → **Spec** (bug/refactor/experiment variants and the Algorithm Note live beside it — see the template index).
- "In what order?" → **Plan** (sequencing only, never a truth source).
- "What does this one change require technically?" → **TRD** (change-level, never living).
- "What is the product / the architecture as it is now?" → the living **PRD** / **SAD** — update in place, never create a dated copy.
- "How do I name variables / classes / functions / files?" → `docs/sad/views/code-conventions.md` (advisory; not a scaffoldable document).

## 2. Living documents and the sync workflow (SAD and PRD)

- The only living documents are the **SAD** (`docs/sad/`) and the **PRD** (`docs/prd/`). Both are updated **in place**; never scaffold a second dated copy of either.
- Every update adds **one row** to that document's `## Revision history` table (`Version | Date | Change summary | Source`).
- Architecture changes go through a **decision/ADR first**; a SAD text edit alone cannot override an accepted decision. After the decision, correct the affected SAD views (and the decision log) in the same work item.

## 3. Template index

| Doc type | Template directory | Output |
|---|---|---|
| plan | `templates/plan/` | `docs/plans/<yyyy-mm-dd>-<slug>.md` |
| adr | `templates/adr/` | `docs/adr/<yyyy-mm-dd>-<slug>.md` |
| spec (incl. bug-spec, refactor-spec, experiment-spec, algorithm-note) | `templates/spec/` | `docs/specs/<yyyy-mm-dd>-<slug>.md` |
| trd | `templates/trd/` — scale rule: quick = ONE single file (≤ 300 words), standard/full = chapter directories (≤ 600 / ≤ 1200); create only the chapters the scale includes | `docs/trd/<yyyy-mm-dd>-<slug>.md` (quick) or `docs/trd/<yyyy-mm-dd>-<slug>/` (standard/full) |
| prd | `templates/prd/` (living — update in place) | `docs/prd/` |
| sad | `templates/sad/` (living — update in place; create the full skeleton in MVP bootstrap mode) | `docs/sad/` |
| context | `templates/context/` | `docs/CONTEXT.md` |
| minutes | `templates/process/` | `docs/meetings/<yyyy-mm-dd>-<slug>.md` |

## 4. Legacy-archive rule

Superseded dated docs move into the matching `archive/` directory
(`docs/trd/archive/`, `docs/prd/archive/`) with `git mv`, and the original path
keeps a minimal redirect `README.md` pointing to the archive and to the current
authority. **Never mix historical and active files at the top level**; archived
content is frozen (no edits, no deprecation banners in place).

## 5. Scaffolding a new document

1. Ask the user for (or infer from the task) the doc **type** and a short **title**.
2. Build the name: `<yyyy-mm-dd>-<title>` where the date is today and the title is a lowercase ASCII hyphenated slug.
3. Read the canonical template(s) from the template index above and create the output listed there. For a TRD, apply the scale rule from `templates/trd/index.md` first.
4. Copy template content into the new files. Fill a placeholder only where the user already gave the answer — leave the rest as placeholders for the user to decide.
5. Repeat the created paths to the user, then add the size-tier reminder: small fixes may skip durable docs entirely and just use `.osp/plan.md`; the tiers and reading guide are documented in `docs/README.md`.
6. For the PRD, sections are separate files so each role loads only what it needs — `index.md` is the navigation entry. A TRD is one file (quick) or a chapter directory (standard/full); a SAD is one living directory whose `index.md` is the reading entry.

Never invent a different naming scheme or location; the templates are canonical. A SAD carries only `type: sad`, `version`, and `applies_to` front-matter; the living PRD carries `type: prd`, `version`, and `applies_to`. Neither gets `id`, `status`, `owner`, `work_item`, or `supersedes` by hand. After creation, suggest the natural next step: PRD → write business.md first; SAD → fill the reading paths and decision log first; TRD → context and affected SAD views first; Spec → acceptance criteria first.

## Merged references (K103)

| Mode | Reference | Absorbed from |
|---|---|---|
| propagate | `references/osp-propagate.md` | `osp-propagate` |
| doc-review | `references/osp-doc-review.md` | `osp-doc-review` |
