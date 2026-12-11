---
id: spec-2026-12-11-osp-why-term-lookup
type: spec
work_item: K105
status: satisfied
supersedes: null
owner: pm
created: 2026-12-11
---

# Spec: Add term lookup to the osp-why explanation channel

- Date: 2026-12-11
- Status: satisfied
- Related ADR(s): none — the teaching and explanation contracts already exist; this adds one mode.
- Related change TRD: none.

## Background

`osp-why` explains block reason codes, restates the current step, replays a step,
and re-pitches a message. The teaching contract already names `docs/CONTEXT.md`
as the vocabulary source and requires a glossary delta when a term is missing,
but no skill action answers a plain "what does X mean" question. This spec adds
that mode to the existing explanation channel; it adds no new skill and no new
teaching layer.

## Acceptance criteria

- [x] The `osp-why` description and `Trigger` name term/concept lookup, and the
      entry's Modes table has a `term` row pointing at `references/osp-why.md`.
- [x] The body reference has a `## Term lookup` section that: reads
      `docs/CONTEXT.md`; answers with the term, definition, and "Avoid" list;
      asks which bounded context when the term is ambiguous; and, when the term
      is missing, explains it plainly and proposes a Term/Definition/Avoid
      glossary delta for approval.
- [x] Term lookup is explain-only: it never edits `docs/CONTEXT.md`, never
      modifies files, never regenerates code, and never opens or moves a ticket.
      The delta is written only after explicit approval.
- [x] `skills/osp-workflow/teaching.md` links term lookup to the `term` mode of
      `osp-why` and keeps `docs/CONTEXT.md` as the vocabulary source.
- [x] A new test asserts the description/trigger/mode and the body protocol
      tokens; the full suite, docs index, and SAD check pass.
- [x] The description stays within the 40-word budget and the entry within the
      120-line budget.

## Verification result (2026-12-11)

- Entry: `osp-why` description names term/concept lookup; Trigger includes term
  lookup and the glossary delta; the Modes table has `| term |
  references/term-lookup.md |`.
- Reference: `skills/osp-why/references/term-lookup.md` (25 lines) covers the
  glossary read, the term/definition/Avoid answer, ambiguity, the missing-term
  delta, and explain-only rules.
- Contract: `skills/osp-workflow/teaching.md` links the `term` mode to `osp-why`.
- Tests: `tests/test_osp_why_term_lookup.py` (5 tests); full suite
  `430 passed, 2 skipped`; docs index `OK (208 entries)`; SAD `OK (15 files,
  0.4.2)`.

## Write-back check

- [x] No architectural decision; no SAD edit required beyond the existing
      explanation-channel description.
- [x] `docs/README.md` mentions term lookup on the `/osp-why` line.
- [x] Kanban K105 moves to done after the evidence passes.
