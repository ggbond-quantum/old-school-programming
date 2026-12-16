---
id: spec-2026-12-16-osp-why-term-triage
type: spec
work_item: K133
status: satisfied
supersedes: null
owner: pm
created: 2026-12-16
---

# Spec: Triage industry-general terms in osp-why term lookup

- Date: 2026-12-16
- Status: satisfied
- Related ADR(s): none — this refines the K105 term-lookup protocol; no new
  skill, mode, or teaching layer.
- Related change TRD: none.

## Background

K105 term lookup treats every missing term the same way: explain plainly,
then propose a Term/Definition/Avoid glossary delta. But the queried term may
be an industry-general term ("hook", "TDD", "checksum") rather than a project
term. `docs/CONTEXT.md` is a **project glossary**; proposing a delta for every
general term repeatedly interrupts the user and, once approved, dilutes the
project vocabulary. The user chose the triage option (2026-12-16): answer
industry-general terms from general knowledge without a delta; propose a
delta only for project-specific terms.

## Decision

A missing term is triaged before any delta is proposed:

- **Industry-general**: a standard industry term with no project-specific
  meaning. Answer from general knowledge in plain words, state that it is a
  general industry term and not a project glossary entry, and do not propose
  a glossary delta.
- **Project-specific**: an OSP concept, or an industry term used in this
  project with a special meaning. Keep the K105 behavior: explain plainly,
  note the glossary gap, propose the Term/Definition/Avoid delta, and write
  only after explicit approval.

The explain-only boundary is unchanged.

## Acceptance criteria

- [x] `references/term-lookup.md` triages a missing term into
      industry-general vs project-specific; the general branch answers from
      general knowledge and proposes no delta; the project branch keeps the
      approval-gated delta.
- [x] The `osp-why` entry Trigger says the delta is for missing project terms.
- [x] `skills/osp-workflow/teaching.md` vocabulary rule and re-pitch step
      route missing terms through the same triage (no contract conflict).
- [x] `docs/README.md` term-lookup sentence reflects the triage.
- [x] A test asserts the triage tokens; the full suite, docs index, and SAD
      check pass.
- [x] Entry stays within the 120-line budget and the description within the
      40-word budget (description unchanged).

## Verification result (2026-12-16)

- Reference: `skills/osp-why/references/term-lookup.md` (30 lines) — step 4
  triages missing terms (ask when unsure), step 5 answers industry-general
  terms from general knowledge with no delta, step 6 keeps the approval-gated
  delta for project terms, step 7 keeps explain-only.
- Entry: Trigger says "propose a glossary delta only for project terms";
  description unchanged (33-line entry, within budget).
- Contract: `teaching.md` two-layer note, vocabulary rule 3, and re-pitch
  step 3c all route through the term-lookup triage.
- Tests: `tests/test_osp_why_term_lookup.py` adds
  `test_missing_terms_triage_general_vs_project`; full suite
  `490 passed, 2 skipped`; docs index `OK (224 entries)`; SAD `OK (15 files,
  0.5.1)`.

## Write-back check

- [x] No architectural decision; no SAD edit required beyond the existing
      explanation-channel description.
- [x] Kanban K133 moves to done after the evidence passes.
