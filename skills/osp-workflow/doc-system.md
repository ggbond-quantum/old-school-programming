# OSP document system (shared contract)

> Shared contract, not a skill; loaded by path ([ADR 2026-12-12](../../docs/adr/2026-12-12-document-system-type-skills.md)).
> One rule, one owner: container rules here, type rules in the type skill,
> fields and budgets in `templates/<type>/`.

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
no `/osp-doc plan`. `.osp/plan.md` remains the runtime session mirror read by
the Stop hook and `osp-status` — state, never a committed document.

## Ownership map

This file owns container rules plus revision history, archive, docs index,
and one writer. Type sections/status/supersede chains: the type skill;
content: the producing design skill. Stage order/gates: `protocol.md`;
consistency: `osp-doc-review`; write-back: `osp-propagate`. External owners:
`README.md`.

## Document tiers (Feature)

| Tier | Durable artifact | Living project docs | Session mirror |
|---|---|---|---|
| T-small | `docs/specs/<date>-<slug>.md` (canonical Spec template, aim <= 400 words) | Change only when a real decision is made -> ADR | `.osp/plan.md` mirrors the `- [ ]` criteria |
| T-medium | `docs/specs/<date>-<slug>.md` | Update the PRD overview and current phase; update affected SAD views and decision log; change TRD only on a major technical-route change | Mirror |
| T-large | Parent Spec + ADR(s) | Update PRD overview/phase and SAD; add ADRs; change TRD only on a major technical-route change | Mirror |

- The PRD and SAD are **project-level living documents**; a TRD is per
  change — never per-feature copies. Without a PRD or SAD, create the
  canonical baseline once (six PRD files + the SAD skeleton) through the
  document skill; no lightweight variant.

## Document tiers (Bug)

| Tier | Durable artifact | Living project docs | Session mirror |
|---|---|---|---|
| T-small | `.osp/plan.md` (primary document; RED evidence and one-line root cause) | Change only when the defect exposes a real decision -> ADR | `.osp/plan.md` |
| T-medium | `docs/specs/<date>-<slug>.md` from `templates/spec/bug-spec.md` | PRD/SAD only when the expectation is undocumented or the root cause changes a convention; change TRD only on a major technical-route change | Mirror |
| T-large | Parent Bug Spec + ADR(s) | Update PRD overview/phase and SAD; add ADRs; change TRD only on a major technical-route change | Mirror |

- A Bug Spec is a Spec variant (`type: spec`), not a new type; its sections
  live in the bug template. A Bug T-large never enters the Feature
  T-large refactor lane — it uses the Bug route's own gates.

## Document tiers (Experiment)

| Tier | Durable artifact | Living project docs | Session mirror |
|---|---|---|---|
| T-small | `docs/specs/<date>-<slug>.md` from `templates/spec/experiment-spec.md` (`mode: diagnostic`) | None by default; a decision the result forces -> ADR | Mirror |
| T-medium | Experiment Spec (`mode: spike`) | Update PRD/SAD only when the conclusion changes product scope or architecture | Mirror |
| T-large | Experiment Spec (`mode: validation`) + ADR when a decision is adopted | Update PRD/SAD when the validated conclusion is adopted | Mirror |

- The Experiment Spec carries `protocol_source`, `mode`, `frozen_at`, and a
  `## Pre-registration` section; evidence lives beside it under
  `experiments/K<n>-<slug>/` (`evidence.json`). An Experiment is never a
  delivery vehicle: adopting its result opens or updates a Feature/Bug item.

## Living vs frozen

- Living: PRD overview, current PRD phase, SAD, glossary — edited in place,
  one revision row per change.
- Frozen after acceptance: TRD, ADR, Spec, Algorithm Note, Minutes — changed
  only by superseding (new file, `supersedes` chain), never edited.

## Front-matter and naming

- Fields per type: the type table; lists and budgets in `templates/<type>/`.
  `work_item` links to the `K<n>` board row; living project docs carry
  `version`/`applies_to`. Date-prefixed slugs; TRD folders add the phase;
  fixed-name documents keep canonical paths.

## Revision history and archive

- Living indexes (PRD overview, SAD) keep a `## Revision history` table,
  newest first.
- Archive by status, never deletion; archived files stay in place, excluded
  from active indexes, never `status: active`.

## Docs index and one writer

- `.osp/docs/index.jsonl` is derived: rebuild with `scripts/osp_docs_index.py`,
  never hand-edit; the watchdog checks drift.
- One writer per document: the producing role owns its edits; convergence
  passes sync each document once (`dispatch.md` budget).