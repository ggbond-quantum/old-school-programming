---
id: adr-2026-12-05-document-management-system
type: adr
work_item: K67
status: proposed
supersedes: null
owner: architect
created: 2026-12-05
---

# ADR: Document management system — living docs, template taxonomy, change-level TRD

- Date: 2026-12-05
- Status: accepted

## Context

Doc rules are scattered across `docs/README.md`, `skills/osp-workflow/protocol.md`,
and per-route files; `osp-doc` is only a scaffolder. The template pool mixes
living, decision, change, and process templates in a flat root. `docs/trd/2026-10-22-osp/`
still carries `Status: active` although it describes the retired 2026-10-22
architecture; `docs/prd/2026-10-27-role-management-system/` documents the retired
runtime without a deprecation marker. `docs/README.md` says T-medium "updates the
project-level living PRD", but no living PRD exists. The external TRD guide
(`wudiclann/project_docs`, `TRD_Guide_zh.md`) defines TRD as a per-requirement
approved baseline (HLD) with scale tiers — compatible with, not contradicting,
the SAD-as-top-level decision ([2026-12-04](2026-12-04-sad-as-top-level-architecture.md)).

## Decision

1. **`osp-doc` is upgraded from scaffolder to the document-management skill**: it
   owns the when-to-write decision tree, the SAD sync workflow, the template
   index, and legacy-doc handling. No new skill is created.
2. **PRD is a project-level living document** (one copy at `docs/prd/`, updated
   in place), like the SAD. Living documents are SAD and PRD only; both carry a
   `## Revision history` table (`Version | Date | Change summary | Source`).
   `docs/CONTEXT.md` stays a glossary without revision history.
3. **Templates are grouped by document type**: `templates/adr/`, `templates/spec/`
   (spec + bug-spec + refactor-spec + experiment-spec + algorithm-note),
   `templates/trd/`, `templates/plan/`, `templates/context/`, `templates/process/`
   (minutes), with `templates/sad/` and `templates/prd/` unchanged.
   `templates/archive/trd/` is deleted (obsolete templates are git history,
   not assets).
4. **TRD stays change-level, never living**; the template aligns with the
   external TRD guide as a directory of one file per chapter (15 chapters,
   `templates/trd/`), with scale tiers quick/standard/full mapped to
   T-small/T-medium/T-large and word budgets 300/600/1200. T-small writes no TRD
   by default (quick single-file TRD only when architecture impact overflows the
   Spec); quick tier stays a single file, standard/full are directories. Chapter
   set: scope/traceability, SAD impact, data model, behavior, interfaces,
   events (optional), file safety, NFR, observability (optional), test strategy,
   rollout/rollback, risks, write-back ownership, review checklist, links/revision log.
5. **Legacy docs are archived with a redirect**, following the 2026-12-02
   precedent: `docs/trd/2026-10-22-osp/` (active status corrected) and
   `docs/trd/2026-10-27-role-management-system/` move to `docs/trd/archive/`;
   `docs/prd/2026-10-27-role-management-system/` moves to `docs/prd/archive/`;
   each original path keeps a README pointing to the current authority.
6. **Enforcement is suggestion-level plus extended mechanical checks**:
   `scripts/osp_sad_check.py` additionally verifies living-doc front-matter,
   revision-history presence (SAD + PRD index), and that no archived doc still
   carries `status: active`. No new gates; the SAD remains outside the done gate.

## Plain-language summary (mandatory, ≤ 150 words)

Think of the docs as three shelves. The **living shelf** holds the two documents
that always describe the system as it is now: the SAD (architecture) and the PRD
(product). They are edited in place and every edit adds a row to a revision
table. The **decision shelf** holds ADRs — one per decision, never edited after
acceptance. The **change shelf** holds per-change TRDs and Specs; a TRD follows
the external guide: 15 small chapter files, and you only create the chapters
your change size needs (quick for small, standard for medium, full for large).
Templates move into one folder per document type so "find the type folder" is
the only rule. Old documents describing the retired runtime get moved into
archive folders with a note pointing to what replaced them. A script check now
catches forgotten status flags and missing revision tables; everything else
stays advisory.

## Alternatives considered

- New separate `osp-docs` skill — rejected: splits the doc responsibility; all
  consumers already route through `osp-doc`.
- TRD as a living project document — rejected: the external guide defines TRD as
  a per-requirement approved baseline; cross-requirement architecture truth
  already lives in the SAD.
- Deprecation banners on legacy docs in place — rejected: mixing active and
  historical files in `docs/trd/` top level is the current mess.
- Flat templates + README index only — rejected: the user chose type directories
  for a stronger, zero-exception rule.
- Done-gate participation for SAD/PRD sync — rejected: contradicts the
  2026-12-04 decision; keep advisory.

## Consequences

- Positive: one owner for doc decisions; a single place answers "when do I write
  PRD/TRD/ADR"; stale `active` flags become detectable; the TRD gains a
  scale-matched structure from the external guide.
- Negative / costs: ~26 template references in `skills/` must be updated; the
  living PRD skeleton must be created so the README stops referencing a
  nonexistent document.
- Follow-ups: PRD content alignment with the external PRD guide is deferred to a
  separate work item (decision 2026-12-05, Q5c); `osp-doc-review` should learn
  the new TRD chapter names in a later pass.
