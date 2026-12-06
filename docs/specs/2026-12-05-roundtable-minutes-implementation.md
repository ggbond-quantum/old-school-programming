---
id: spec-2026-12-05-roundtable-minutes-implementation
type: spec
work_item: K63
status: active
supersedes: null
owner: engineer
created: 2026-12-05
---

# Spec: Roundtable triggers, evidence discipline, and meeting minutes

- Date: 2026-12-05
- Status: satisfied
- traces_to: ADR [2026-12-05-roundtable-and-minutes](../adr/2026-12-05-roundtable-and-minutes.md), amended ADR [2026-12-03-decision-support-and-teaching-layer](../adr/2026-12-03-decision-support-and-teaching-layer.md)
- Tech refs: SAD [views/data-and-state](../sad/views/data-and-state.md), [09 decision log](../sad/09_architecture_decisions.md)

## Background

The ADR pins the suggestion-tier trigger contract (must-propose, never a gate),
two effectiveness mechanisms (consensus-too-fast detection, two-tier evidence
discipline), meeting minutes as a new durable document type, and the
handoff-only write-back to ADRs. This spec pins the file-level delivery.

## Acceptance criteria

- [x] `skills/osp-workflow/roundtable.md` exists beside `protocol.md` and `teaching.md`: the trigger table with exactly three scenarios (requirement conflict in framing; T-large option comparison; one-way-door stress test), each with timing, suggested cast, and exclusions (review pre-flight, non-deterministic bug debates → Experiment children); the must-propose suggestion-tier rule (AM/route must propose, user decides); the never-a-gate / never-an-attention-ticket rule; the handoff write-back rule (roundtable never writes ADR/TRD/Spec directly).
- [x] `skills/osp-party-mode/SKILL.md` is upgraded in place (name unchanged): consensus-too-fast detection (first round without opposition → moderator appoints a devil's advocate for one more round; the result, including "why there was none", is recorded); independent mode suggested for the one-way-door stress test; two-tier evidence discipline (in-round: key claims carry evidence or are marked opinion; close: only evidence-backed decisions enter the closing table, the rest degrade to unresolved conflicts); the close flow offers minutes and states the handoff path; the open-ended session rule and "never write unasked" are preserved.
- [x] `templates/process/minutes.md` exists: front-matter (`type: minutes`, `date`, optional `work_item`) and sections — Topic, Cast, Main conflicts (including the consensus-check result), Conclusions (each with an evidence reference), Unresolved, Next action.
- [x] A first minutes document can be indexed: `scripts/osp_docs_index.py rebuild` accepts `type: minutes` files under `docs/meetings/`, and `scripts/osp_watchdog.py check` does not flag a well-formed minutes file's front-matter (covered end-to-end by the temp-root test calling `scan_docs` + `check_front_matter`).
- [x] The three route files reference the contract at their trigger points: `skills/osp-feature` framing stage, `skills/osp-architecture` option-comparison and one-way-door stages, `skills/osp-algorithm` metric-gate stress test (reference, not restatement).
- [x] `docs/README.md` documents the Minutes type and the roundtable trigger contract (done in the same work item as the ADR).
- [x] A routing/fixture test (e.g. `tests/test_osp_roundtable.py`) asserts: roundtable.md trigger table and suggestion-tier rules present; SKILL.md detection/evidence/close rules present with "keep going until the user signals done" unchanged; minutes template sections and front-matter; docs-index acceptance of `type: minutes`; route references exist.
- [x] Full test suite passes (`python -m pytest`) — 195 passed.
- [x] Docs index rebuilt: `python scripts/osp_docs_index.py rebuild` then `check` — 129 entries, no drift.

## Write-back check

After all criteria pass, close the loop before declaring done:

- [ ] New architectural decision made? → already recorded in ADR [2026-12-05-roundtable-and-minutes](../adr/2026-12-05-roundtable-and-minutes.md) (K62)
- [ ] Conventions or architecture changed? → SAD views (BB1/BB3/BB6, data-and-state) and decision log updated in the same work item (done in K62)
- [ ] Project structure changed? → `docs/meetings/` recorded in the docs-type contract; docs index rebuilt
