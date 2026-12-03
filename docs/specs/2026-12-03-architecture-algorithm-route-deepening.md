---
id: spec-2026-12-03-architecture-algorithm-route-deepening
type: spec
work_item: K58
status: active
supersedes: null
owner: engineer
created: 2026-12-03
---

# Spec: Architecture and Algorithm route deepening (decision-support + teaching layer)

- Date: 2026-12-03
- Status: satisfied
- traces_to: ADR [2026-12-03-decision-support-and-teaching-layer](../adr/2026-12-03-decision-support-and-teaching-layer.md)
- Tech refs: TRD [02-lifecycle-and-gates](../trd/2026-12-02-super-agent-workflow/02-lifecycle-and-gates.md), [03-attention-protocol](../trd/2026-12-02-super-agent-workflow/03-attention-protocol.md)

## Background

The ADR pins the two-layer model: a decision-support layer (plain-language briefs owned by the route gates) and a teaching layer (style rules + re-pitch protocol in one shared contract, consumed by the routes and `osp-why`). This spec pins the file-level delivery.

## Acceptance criteria

- [x] `skills/osp-workflow/teaching.md` exists beside `protocol.md`: style rules (ASD-STE-style sentences, term-first-explanation, `docs/CONTEXT.md` as vocabulary source, brief word budget) and the re-pitch protocol (stop, acknowledge, re-pitch with context, glossary routing, explain-only).
- [x] `skills/osp-why/SKILL.md` gains a re-pitch capability as its fourth function and references `../osp-workflow/teaching.md` for style instead of restating the rules; the explain-only rule is preserved.
- [x] `skills/osp-architecture/SKILL.md` carries the full stage table (7 stages, each with inputs / outputs / gate / decision-support), the decision-class compression rule (two-way small reversible may skip review by AM evidence gate; one-way never skips review or brief), the one-way-door brief requirement (brief in the ADR before the ticket opens, ticket references the section), and checkpoint explanations for stages 2–5; the "basic content" disclaimer is gone.
- [x] `skills/osp-algorithm/SKILL.md` carries the stage-table form of its 9 steps plus the three client gates (metric / protocol / verdict), each with the three-piece brief written into the Algorithm Note before the ticket opens; child-experiment, instrument-TDD, protocol-freeze, and parent-close rules are unchanged.
- [x] `templates/adr.md` and `templates/algorithm-note.md` contain a mandatory `## Plain-language summary` section (≤ 150 words, beginner reader, states why).
- [x] A routing/fixture test (e.g. `tests/test_osp_teaching_layer.py`) asserts: teaching.md rules present, `osp-why` re-pitch + contract reference, both routes' stage tables and brief gates, no "basic content" text, templates' summary sections.
- [x] Full test suite passes (`python -m pytest`) — 166 passed.
- [x] `docs/README.md` and the rebuilt docs index reference the ADR and the teaching contract; TRD 03 carries the decision-ticket brief delta.

## Write-back check

After all criteria pass, close the loop before declaring done:

- [x] New architectural decision made? → ADR [2026-12-03-decision-support-and-teaching-layer](../adr/2026-12-03-decision-support-and-teaching-layer.md)
- [x] Conventions or architecture changed? → TRD 03 decision-ticket brief delta added
- [x] Project structure changed? → docs index rebuilt: `python scripts/osp_docs_index.py rebuild`
