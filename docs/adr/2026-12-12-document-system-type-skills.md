---
id: adr-2026-12-12-document-system-type-skills
type: adr
work_item: K109
status: accepted
supersedes: null
owner: client
created: 2026-12-12
---

# ADR: Rebuild the document-skill surface by document type

- Date: 2026-12-12
- Status: accepted (client decision)
- Related: [docs/intent/docs.md](../intent/docs.md) (client intent); [ADR 2026-12-11 skill surface consolidation](2026-12-11-skill-surface-phase-consolidation.md) — this ADR reverses its merge for the document skills only.

## Context

- `osp-doc` carries four jobs: the document-type decision tree, PRD scaffolding, consistency review, and write-back. `osp-prd` carries four more: PRD authoring, product brief, PR/FAQ, and UX flows. Each mode is a former skill, so the triggers overlap and every caller must know which mode to load.
- The PRD container contract is restated in four places — [docs/README.md](../README.md), `skills/osp-doc/references/osp-doc.md`, `templates/prd/`, and each `osp-prd` mode — and they have drifted: the template carries `id/status/owner/work_item/created` without `version`, `osp-doc` forbids those fields on a living document, and the live PRD carries `id/type/version/applies_to`. Word budgets appear in both the template comments and `osp-prd` step 5.
- The client's document-system intent ([docs/intent/docs.md](../intent/docs.md)) assigns one skill per document type with an explicit lifecycle: PRD and TRD are phased in the requirements stage, the SAD is arc42 and versioned in architecture/algorithm design, and the Spec serves implementers. It retires the product brief, PR/FAQ, and UX as separate artifacts and replaces the Plan document type with the Spec.
- Active-surface references to change: `osp-doc` 92, `osp-ux` 16, `osp-product-brief` 15, `osp-prfaq` 9, `docs/plans` 6, "Plan + Spec" 7.

## Decision

1. Rebuild the document surface by type: `osp-prd`, `osp-trd`, `osp-sad`, `osp-adr`, and `osp-spec` each own one type's "when to write, template and sections, status values, and supersede chain". `osp-doc` is deleted.
2. `osp-doc-review` (consistency review) and `osp-propagate` (write-back) become independent skills; they are cross-type procedures, not document types.
3. A shared contract `skills/osp-workflow/doc-system.md` owns the container rules: type list, location, naming, front-matter, living vs frozen, revision history, archive, docs index, one writer, and the ownership map. Templates stay the only source of field lists and word budgets.
4. Type skills own the document contract, not the design method: `osp-architecture-design` and `osp-algorithm` keep producing design content and call the type skill to record it.
5. The PRD adopts the phased model: a living overview (functional framework, phase table, change comparison, business flow) plus one phase document per phase; a new phase opens only for a new feature or a major change.
6. The TRD is introduced only for a major technical-route change (a new algorithm, a new interface, and the like) and is written in the requirements stage per phase.
7. `osp-product-brief`, `osp-prfaq`, and `osp-ux` are deleted. `osp-prd` keeps a one-time pre-phase questioning step, and each phase document keeps a minimal behavior/states/failure-path section.
8. The Plan document type is retired (`docs/plans`, `templates/plan`, `/osp-doc plan`); `.osp/plan.md` remains the runtime session mirror.
9. The repeated-sentence guard extends from skill entries to `references/`, so the split cannot regrow duplicate rules.

## Plain-language summary (mandatory, ≤ 150 words)

Two document skills each carry several unrelated jobs today, so the PRD contract is written four times and has already drifted: the template, the rule, and the live file disagree about which fields a PRD has. This decision gives every document type its own skill — PRD, TRD, SAD, ADR, Spec — and moves the shared rules (where files live, naming, front-matter, archiving, the docs index) into one contract file. Reviewing documents and writing them back become their own skills. The PRD becomes a living overview plus one frozen document per phase; a TRD appears only when the technical route really changes; the Spec replaces the old Plan. The cost: the registered surface grows from 31 to 36 skills, and the live PRD must migrate to the phased layout.

## Alternatives considered

- Keep the two skills and only deduplicate the rules — cheapest, but each skill keeps four jobs and the trigger descriptions keep overlapping.
- Split only the current contents (`osp-doc` → doc/review/propagate, `osp-prd` → prd/brief/prfaq/ux) — restores an earlier shape without the type-based lifecycle the client wants.
- Keep a thin `osp-doc` as the type decision tree — one more entry for a table the contract already carries.
- Keep the six-file living PRD — a smaller migration, but it rejects the phased model in the client intent.

## Consequences

- Surface: 31 → 36 registered skills; about 500 more description characters per session; body duplication falls because each type rule has one owner.
- Migration: 127 path and name references plus the "Plan + Spec" wording; `protocol.md`, seven routes, four role packages, the SAD views, and the tests move with them.
- `osp_sad_check` gains PRD phase-document rules; the live PRD becomes an overview plus a phase-1 document, and the old six files are archived.
- Deleting the UX skill drops the accessibility and interaction-contract method; phase documents keep behavior, states, and failure paths only. Deleting the brief and PR/FAQ drops discovery and concept stress-testing as standalone flows; `osp-prd` keeps a one-time questioning step.
- Follow-ups: K110 (skills and registry), K111 (PRD phase migration), K112 (TRD trigger and Plan retirement).
