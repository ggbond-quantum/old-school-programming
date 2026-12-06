---
id: spec-2026-12-05-doc-management-skill
type: spec
work_item: K67
status: draft
supersedes: null
owner: architect
created: 2026-12-05
---

# Spec: Document management skill — osp-doc upgrade, template taxonomy, TRD chapters

- Date: 2026-12-05
- Status: draft
- traces_to: living PRD skeleton `docs/prd/index.md` (created by this task)
- Tech refs: SAD `docs/sad/index.md` + ADR [2026-12-05-document-management-system](../adr/2026-12-05-document-management-system.md)

## Background

`osp-doc` is upgraded from a scaffolder to the document-management skill per the
ADR. This covers the template taxonomy (one directory per document type), the
TRD template re-aligned with the external TRD guide (15 chapter files, scale
tiers), the living PRD skeleton with revision history, legacy-doc archiving,
and the extended mechanical checks in `osp_sad_check.py`.

## Acceptance criteria

- [x] `skills/osp-doc/SKILL.md` contains: (a) a when-to-write decision tree for
      plan/adr/spec/prd/trd/sad keyed to size tiers (T-small: Spec only, no TRD
      by default; T-medium: living PRD update + Spec + optional change TRD;
      T-large: PRD + SAD + TRD + ADR + parent/child Specs); (b) the SAD/PRD sync
      workflow (update in place, add a revision-history row, SAD changes go
      through a decision first); (c) the template index table mapping each doc
      type to its `templates/<type>/` directory; (d) the legacy-archive rule.
- [x] Templates are grouped by type: `templates/adr/adr.md`, `templates/spec/`
      (spec.md, bug-spec.md, refactor-spec.md, experiment-spec.md,
      algorithm-note.md), `templates/trd/` (index + 15 chapter files),
      `templates/plan/plan.md`, `templates/context/context.md`,
      `templates/process/minutes.md`; `templates/sad/` and `templates/prd/`
      unchanged; `templates/archive/trd/` deleted. `grep -r "templates/trd-change.md\|templates/bug-spec.md\|templates/refactor-spec.md\|templates/experiment-spec.md\|templates/algorithm-note.md\|templates/adr.md\|templates/plan.md\|templates/context.md\|templates/minutes.md" skills/ docs/` returns no old-path hits after the update.
- [x] `templates/trd/` implements the ADR chapter set (scope/traceability,
      sad-impact, data-model, behavior, interfaces, events opt, file-safety,
      nfr, observability opt, test-strategy, rollout-rollback, risks,
      write-back-ownership, review-checklist, links-revision-log), with a scale
      table in `index.md` (quick = 01/02/10/11 as one single file, standard =
      1–5 + 10/11/13/14 + opt 6/7/8/9/12, full = all) and word budgets
      300/600/1200; chapter files mark their tier (e.g. `[standard+]`).
- [x] SAD (`docs/sad/index.md`) and the living PRD (`docs/prd/index.md`) both
      have a `## Revision history` table with columns `Version | Date | Change
      summary | Source`; the SAD row 1 records 0.3.1 / 2026-12-04 SAD
      introduction; the PRD is a skeleton (distilled from SAD 01/03/04, no
      invented content) with front-matter `type: prd`, `version`, `applies_to`.
- [x] Legacy docs archived with redirects: `docs/trd/archive/2026-10-22-osp/`
      (its index no longer says `Status: active`), `docs/trd/archive/2026-10-27-role-management-system/`,
      `docs/prd/archive/2026-10-27-role-management-system/`; each original path
      keeps a README stating what replaced it (SAD 0.3.1 / living PRD).
- [x] `scripts/osp_sad_check.py` extended with three checks (each with tests):
      living-doc front-matter completeness (SAD: type/version/applies_to; PRD:
      type/version), revision-history presence in SAD + PRD index, and no
      `status: active` under `docs/trd/archive/` or `docs/prd/archive/`. Existing
      version-equality behavior unchanged; `uv run pytest -q` passes.
- [x] `docs/README.md` document-type table updated: PRD = living directory
      (index + five sections + archive/), TRD = per-change directory (or
      quick single file), template paths point at the new type directories;
      the size-tier section references the osp-doc decision tree instead of
      duplicating it.

## Write-back check

- [x] New architectural decision made? → this ADR ([2026-12-05](../adr/2026-12-05-document-management-system.md)); flip to accepted on approval
- [x] Architecture changed? → update SAD 05 (building block view: templates
      section) + 08 (front-matter/file contracts) and the decision log
- [x] Non-trivial technical requirements? → change TRD only if the
      `osp_sad_check.py` extension turns out non-trivial (quick TRD otherwise)
- [x] Project structure changed? → refresh the digest: `python scripts/osp_init.py`
