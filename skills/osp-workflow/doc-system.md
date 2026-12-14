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

- `.osp/docs/index.jsonl` is a derived cache. After any document change run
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
