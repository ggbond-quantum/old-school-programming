---
name: osp-refactor
description: '[Design & refactoring] Clarify and execute a behavior-preserving refactor inside a T-large Feature or Bug: a 12-dimension Refactor brief, characterization tests, and small test-driven batches. Not a work type or standalone item.'
---

# OSP Refactor

Provide a behavior-preserving refactor method for a T-large Feature or Bug.

## Trigger

- Clarify and execute refactor content inside a T-large Feature or Bug: a 12-dimension Refactor brief, characterization tests, and small test-driven batches.
- Not a work type or standalone item.

## Procedure

1. Scope: this method is not a work type; there is no standalone refactor item and no `refactor` board type. Use inside `../osp-feature/routes/feature-refactor.md` and `../osp-bug/routes/bug-refactor.md` when the structural work needs its content clarified before implementation. Do not use for a T-small/T-medium Feature or Bug, a standalone refactor request, or a behavior change outside a T-large lane.
2. Step 1 — Clarify the refactor content. Inputs: the parent Spec and its behavior contract, the target area, and the repository at HEAD.
3. Map the target area: modules, callers, data flow, tests, and the impact radius. Every load-bearing claim carries `file:line` evidence; record unknowns and never invent an import edge.
4. If the Serena MCP is installed, load `../serena/SKILL.md` and query symbols, definitions, and references before broad file reads; symbol-level edits and diagnostics are available too. The fallback is file reads + grep. Record the path used: `tool: serena` or `fallback: file reads + grep`.
5. Judge the 12 dimensions as **keep**, **change**, or **N/A + reason**, then write `## Refactor brief` in the parent Spec.

| # | Dimension | Question | Brief entry |
|---|---|---|---|
| 1 | External behavior and contract | Which behavior, interfaces, data formats, or side effects must not change? | Invariants + characterization tests |
| 2 | Code structure | Where does the current structure obstruct understanding or change? | Structure problem and target shape |
| 3 | Responsibility allocation | Which unit does too much, too little, or sits in the wrong place? | Responsibility moves |
| 4 | Dependency relations | Which dependencies are hidden, cyclic, or pointing the wrong way? | Dependency changes |
| 5 | Abstraction and interfaces | Which abstraction leaks, is too wide, or too narrow? | Interface changes |
| 6 | Duplication and variation points | What should be merged, and what should vary separately? | Consolidation and seam strategy |
| 7 | Readability and cognitive load | What requires jumping across modules to understand one concept? | Readability actions |
| 8 | Module boundaries and architecture | Are boundaries drawn in the wrong place? | Boundary changes |
| 9 | Test maintainability | Are tests brittle, duplicated, or slow? | Test refactor strategy |
| 10 | Internal API and data representation | Are internal APIs or data shapes awkward? | API and data changes |
| 11 | Change cost and impact radius | How many callers, modules, and batches are affected? | Scope and order |
| 12 | Risk and validation strategy | What is most likely to go wrong, and how is it verified or rolled back? | Risk table and validation plan |

6. Brief sections: goal / non-goals; external behavior and contract; scope and target structure; dimension findings; batch plan; test and verification strategy; risks, rollback, and impact radius. Content gate: all 12 dimensions have a conclusion, the behavior contract is explicit, every batch is independently verifiable, and no load-bearing unknown remains.
7. Step 2 — Refactor the code. Record the Behavior baseline and add characterization or regression tests first, fixing the current behavior; the baseline must be green.
8. Execute one structural intent per batch. A seam with multiple callers uses expand -> migrate -> contract; a single-caller local change may replace in place.
9. After every batch, run the focused tests and the full suite. Public behavior and public assertions stay unchanged; tests may move to a new seam.
10. Run `osp-code-review` with the refactor lens on every structural batch. If a batch requires a behavior change, stop: the behavior change belongs to the Feature/Bug final batch, not to a structural batch.
11. Outputs: `## Refactor brief` in the parent Spec; per-batch test and review evidence; the structure-goal evidence at acceptance. Acceptance is baseline verify (`../osp-integrated-acceptance/references/baseline.md`) plus the structure goal; a one-way target goes through `../osp-architecture-design/SKILL.md`.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Content gate: the Refactor brief exists, all 12 dimensions are answered, and the behavior contract is explicit.
- Characterization gate: tests pin the current behavior before the first structural change.
- Batch gate: every batch keeps the baseline green and changes no observable behavior.
- Review gate: the refactor lens has no open Blocker/High.
- Acceptance gate: baseline verify plus the structure goal.

## Stop

- No behavior change, defect fix, new dependency, or drive-by cleanup.
- No standalone refactor type, branch, or merge; no child Ks — one parent Spec and one parent branch.
- No design decision substituted for an ADR; a one-way target still goes through `osp-architecture-design`.
- Never self-accept.
