---
id: spec-2026-12-08-t-medium-doc-convergence
type: spec
work_item: K88
status: satisfied
supersedes: null
owner: r-analyst
created: 2026-12-08
severity: P2
size: T-medium
size_history: none
---

# Spec: Bug — T-medium requirement/architecture document convergence loop

## Observed vs expected

**Observed.** In the supplied AM work log (K5 component editing, 2026-12-08 15:04–20:38), before any implementation, the architecture stage ran 3 full cross-role document-sync cycles: a design sub-step was followed by a UX PRD update and an r-analyst Spec update, plus a PM index/roadmap sync and a UX `features.md` correction. Exact sequence: 18:00 Spec commit → 18:21 PM sync → 18:46 UX fix → 19:11 domain commit → 19:21 UX PRD sync → 19:34 Spec sync → 20:02 module commit → 20:06 UX PRD sync → 20:23 Spec sync → 20:38 final architecture. The AM only declared "stop requirements role round trips" at 20:23, after the loop had already run.

**Expected.** The stage-2 PRD/Spec are a framing baseline. Stage 3 produces design deltas in a fixed order with no PRD/Spec edits between sub-steps. At architecture exit there is a single batched document-convergence pass; no role is re-dispatched for a per-sub-step document sync. A second sync round requires a named new decision or a client ticket.

**Expectation source.** Client confirmation in this report; the missing contract is written back into the route and protocol (an undocumented but client-confirmed expectation is still a Bug).

## Impact

T-medium Feature requirements/architecture stage; all user-visible features; roles r-analyst, PM, ux-designer, architect; AM dispatch loop; documents Spec/PRD/TRD/SAD. No code or data impact.

## Reproduction (RED)

Two recorded signatures.

1. Behavioral: the supplied AM work log, 2026-12-08 15:04–20:38, counted above.
2. Contract regression test, written before the fix:
   ```
   .venv\Scripts\python.exe -m pytest tests\test_osp_feature_route.py -q
   ```
   Before the fix it failed 4/4:
   ```
   FAILED ...test_t_medium_has_a_single_document_convergence_stage - AssertionError: architecture design deltas
   FAILED ...test_protocol_has_the_stage_handoff_budget - AssertionError: Stage convergence and handoff budget
   FAILED ...test_problem_definition_marks_the_t_medium_baseline - assert 'framing baseline' in ...
   FAILED ...test_am_loop_enforces_the_handoff_budget - AssertionError: at most two dispatches per stage
   ```

## Root cause

1. `skills/osp-feature/routes/feature-agile.md` — stage 2 writes the PRD and Spec, stage 3 does UX/domain/module/architecture design; there is no convergence stage.
2. `skills/osp-problem-definition/SKILL.md` — single-writer ownership (PM writes PRD, r-analyst writes Spec) forces a cross-role dispatch for every cross-document consequence.
3. `skills/osp-feature/routes/feature-agile.md` — stage 3 only says merge SAD/change-TRD deltas; it never says when or how the PRD/Spec absorb them.
4. `skills/osp-workflow/protocol.md` — each role handoff is a separate AM message; there is no handoff budget.
5. `skills/osp-triage/SKILL.md` — the attention budget counts human touches only, so agent-to-agent handoff loops are unbounded.
6. `roles/am/SKILL.md` — "one self-contained brief at a time" serializes every consequence.
7. Contrast: `skills/osp-feature/routes/feature-architecture.md` already orders UX → domain → codebase → architecture and has a single propagation gate; T-medium lacks it.

## Fix scope

- `skills/osp-feature/routes/feature-agile.md` — split stage 3 into ordered design deltas + stage 4 document convergence; add framing-baseline, ordered-deltas, one-pass, and handoff-budget rules; add AM checklist items.
- `skills/osp-workflow/protocol.md` — add "Stage convergence and handoff budget"; add a T-medium baseline note.
- `skills/osp-problem-definition/SKILL.md` — mark the T-medium PRD/Spec as a framing baseline finalized at the convergence pass.
- `roles/am/SKILL.md` — per-stage dispatch cap and batched-revision rule; prohibit per-sub-step document-sync dispatches.
- `tests/test_osp_feature_route.py` — regression contract test.
No code, no new dependency, no behavior change outside the workflow documents and their tests.

## Regression (GREEN)

```
.venv\Scripts\python.exe -m pytest tests\test_osp_feature_route.py -q   → 4 passed
.venv\Scripts\python.exe -m pytest -q                                  → 357 passed, 2 skipped
git diff --check                                                        → clean
```
The test pins the route's convergence stage, the protocol budget, the problem-definition baseline wording, and the AM dispatch rule.

## Acceptance criteria

- [x] The T-medium route names a single document convergence stage after the architecture deltas and before implement.
- [x] The route fixes the design order (UX → domain → codebase → architecture) and forbids PRD/Spec edits between sub-steps.
- [x] The protocol defines a per-stage handoff budget: one sync per document; at most two dispatches per role per stage; a third needs a named new decision or client ticket.
- [x] The AM role requires one batched revision brief per role per stage and forbids per-sub-step document-sync dispatches.
- [x] Problem-definition text marks the T-medium Spec/PRD as a framing baseline finalized at the convergence gate.
- [x] The regression test fails before the fix and passes after; the full suite passes.
- [x] No unrelated files changed.

## Review

Independent reviewer PASS (2026-12-08): RED reproduced 4/4 on the pre-fix master content, GREEN 4/4 on the branch, full suite 357 passed / 2 skipped, `git diff --check` clean, `osp_check.py` healthy. The diff contains only the Spec, the K88 board row, the four workflow/role documents, and the regression test; no product code or dependency change. The reviewer noted that `test_problem_definition_marks_the_t_medium_baseline` is deliberately coarse (two tokens, both absent on master); no action. Client accepted 2026-12-08 (`执行 1-3`); merged to master as `2cf9807`; full suite 357 passed, 2 skipped after the merge.
