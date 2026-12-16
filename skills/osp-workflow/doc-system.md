# OSP document system (shared contract)

> Shared contract, not a skill. Document skills, design skills, and roles load it
> by path, effective from K110 when the type skills replace `osp-doc`. The
> decision is [ADR 2026-12-12](../../docs/adr/2026-12-12-document-system-type-skills.md).
>
> One rule, one owner: container rules live here, type rules live in the type
> skill, field lists and word budgets live in `templates/<type>/`.

## Type table

| Type | Owner skill | Location | Naming | Lifecycle | Front-matter |
|---|---|---|---|---|---|
| PRD overview | `osp-prd` | `docs/prd/index.md` | fixed | living; one revision row per change | `id`, `type: prd`, `version`, `applies_to` |
| PRD phase | `osp-prd` | `docs/prd/` | `<yyyy-mm-dd>-p<n>.md` | editable while current; frozen when the next phase opens | `id`, `type: prd`, `work_item`, `status`, `owner`, `created` |
| TRD | `osp-trd` | `docs/trd/` | `<yyyy-mm-dd>-p<n>-<slug>/` | frozen after acceptance | `id`, `type: trd`, `work_item`, `status`, `owner`, `created` |
| SAD | `osp-sad` | `docs/sad/` | fixed arc42 skeleton | living; the version pair follows the software version | `type: sad`, `version`, `applies_to` |
| ADR | `osp-adr` | `docs/adr/` | `<yyyy-mm-dd>-<slug>.md` | frozen; superseded, never edited | `id`, `type: adr`, `work_item`, `status`, `supersedes`, `owner`, `created` |
| Spec | `osp-spec` | `docs/specs/` | `<yyyy-mm-dd>-<slug>.md` | frozen | `id`, `type: spec`, `work_item`, `status`, `owner`, `created` |
| Algorithm Note | the algo-designer (manual) | `docs/algorithms/` | `<yyyy-mm-dd>-<slug>.md` | frozen | as its template |
| Minutes | the route that convened it | `docs/meetings/` | `<yyyy-mm-dd>-<slug>.md` | frozen | `type: minutes`, `date`, optional `work_item` |
| Glossary | written by `osp-propagate` | `docs/CONTEXT.md` | fixed | edited in place; no version rule | none |

`Plan` is retired as a document type: no `docs/plans/`, no `templates/plan/`,
no `/osp-doc plan`. `.osp/plan.md` remains the runtime session mirror read by the
Stop hook and `osp-status`; it is state, never a committed document.

## Ownership map

| Rule | Owner |
|---|---|
| Type list, location, naming, front-matter, living vs frozen, revision history, archive, docs index, one writer | this file |
| When a type is required, its sections, status values, and supersede chain | the type skill, or the manual template for an Algorithm Note |
| What the document says: product intent, design conclusions, technical conditions, decision rationale | the producing design skill and role |
| Stage order and stage gates | `protocol.md` and the type routes |
| Cross-document consistency review | `osp-doc-review` |
| Write-back order | `osp-propagate` |
| Field list and word budget | `templates/<type>/` |

## Document tiers (Feature)

| Tier | Durable artifact | Living project docs | Session mirror |
|---|---|---|---|
| T-small | `docs/specs/<date>-<slug>.md` (canonical Spec template, aim <= 400 words) | Change only when a real decision is made -> ADR | `.osp/plan.md` mirrors the `- [ ]` criteria |
| T-medium | `docs/specs/<date>-<slug>.md` | Update the PRD overview and the current phase document; update the affected SAD views and decision log; add a change TRD only when a major technical route changes | Mirror |
| T-large | Parent Spec + ADR(s) | Update the PRD overview and phase document and the SAD; add ADRs; add a change TRD only when a major technical route changes | Mirror |

- The PRD and SAD are **project-level living documents**; a TRD is per change.
  Never create per-feature copies of the PRD or SAD.
- Document formats and authoring procedures belong to the separate document
  skill. This route only names artifacts and minimum contracts.
- If a project has no PRD or SAD, create the canonical baseline once (six PRD
  files + the SAD skeleton) through the document skill; do not invent a
  lightweight variant.
- A T-medium Spec and PRD written at framing are a baseline; the route's
  document-convergence pass owns the final sync.
- Bug / Experiment T-small document policy belongs to their routes.

## Document tiers (Bug)

| Tier | Durable artifact | Living project docs | Session mirror |
|---|---|---|---|
| T-small | `.osp/plan.md` (primary document; RED evidence and one-line root cause) | Change only when the defect exposes a real decision -> ADR | `.osp/plan.md` |
| T-medium | `docs/specs/<date>-<slug>.md` from `templates/spec/bug-spec.md` | Update the PRD/SAD only when the expectation is undocumented or the root cause changes a convention; add a change TRD only when a major technical route changes | Mirror |
| T-large | Parent Bug Spec + ADR(s) | Update the PRD overview and phase document and the SAD; add ADRs; add a change TRD only when a major technical route changes | Mirror |

- A Bug Spec is a Spec variant (`type: spec`); it is not a new artifact type.
- Root cause is written before GREEN; the regression test stays.

## Document tiers (Experiment)

| Tier | Durable artifact | Evidence | Session mirror |
|---|---|---|---|
| T-small | `docs/specs/<date>-<slug>.md` (a diagnostic aims <=500 words) | `experiments/K<n>-<slug>/` plus `evidence.json` | `.osp/plan.md` mirrors the criteria |
| T-medium | `docs/specs/<date>-<slug>.md` from `templates/spec/experiment-spec.md` | Same | Mirror |
| T-large | Full Spec plus a reviewer protocol design review before the run | Same | Mirror |

- Every size gets a durable Spec; `.osp/plan.md` is never the Experiment's
  primary document because the frozen pre-registration must be committed.
- The Spec is `type: spec`; additive front-matter keys are `mode`, `frozen_at`,
  and `protocol_source`.
- The `## Pre-registration` section is committed before the first run; a later
  change is a new Experiment child.
- A standalone Experiment uses `docs/specs/`; a child Experiment uses the same
  location and records `protocol_source: K<parent>`.

## Living and frozen

- **Living**: the PRD overview and the SAD. Update in place, never a second dated
  copy, and add one `## Revision history` row per change.
- **Frozen**: a PRD phase document once its successor opens, a TRD, an ADR, a
  Spec, an Algorithm Note, and Minutes. A change needs a new document or a
  superseding ADR, never an in-place rewrite of accepted content.
- `docs/CONTEXT.md` is edited in place and carries no version.

## Front-matter rules

- A living document carries no `status` field; its status is a body line
  (`- Status:`). A frozen document carries `status`, plus `supersedes` when it
  replaces another document.
- The SAD's `version` and `applies_to` must equal the software version when the
  project declares one (`VERSION`, then `scripts/version.py`); without a version
  file the pair is checked for internal consistency only, and a project without
  `docs/sad/` is not applicable. `osp_sad_check.py` enforces it at release.
- The PRD overview's `version` is the document version and `applies_to` follows
  the software version; neither is release-gated.
- Never hand-add an inferred field: `id`, `status`, `owner`, and `created` follow
  the type's row above and nothing else.

## Naming

Lowercase ASCII, hyphenated. A phase document carries `p<n>`; a date, once
assigned, never changes. Never rename a document to "latest" or add a second
"current" copy.

## Revision history

- The SAD `index.md` and the PRD overview only, one row per update: version,
  date, change summary, source.
- Frozen documents gain no rows; their history is the supersede chain.

## Archive

- A superseded PRD phase document and a closed TRD move to `<type>/archive/`
  with `git mv`; the old path keeps a redirect `README.md` pointing at the
  archive and the current authority.
- ADRs, Specs, and Algorithm Notes are dated and stay in place; an ADR is
  superseded by a new file, never moved or rewritten.
- Archived content is frozen: no edits, no deprecation banners in place.

## Docs index

- `.osp/docs/index.jsonl` is a derived cache, derived from document
  front-matter. After any document change run
  `python scripts/osp_docs_index.py rebuild` then `check`.
- A conflict between the index and a document resolves in favour of the document;
  the index is rebuilt, never trusted over the file.

## One writer

- One writer per file: the SAD and change TRDs by `architect`, the PRD by `pm`, a
  Spec by its producing lead, an ADR by its decision owner, Minutes by the route
  lead that convened the roundtable.
- `osp-propagate` updates the living documents after the producing role accepts
  the delta; the reviewer checks the result and never writes it.

## Boundaries

This contract does not own content requirements, design methods, review lenses,
write-back steps, or role duties. Those live in the type skill, the design skill,
`osp-doc-review`, `osp-propagate`, and the role packages.
