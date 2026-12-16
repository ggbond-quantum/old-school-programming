---
name: osp-refactor
description: '[Design & refactoring] Clarify and execute a behavior-preserving refactor inside a T-large Feature or Bug: a 12-dimension Refactor brief, characterization tests, and small test-driven batches. Not a work type or standalone item.'
---

# OSP Refactor

## Trigger

- Refactor content inside a T-large Feature or Bug: a 12-dimension Refactor
  brief, characterization tests, and small test-driven batches.
- Not a work type or standalone item.

## Procedure

1. Scope: no standalone refactor item and no `refactor` board type. Use inside
   `../osp-feature/routes/feature-refactor.md` or
   `../osp-bug/routes/bug-refactor.md`; never for a T-small/T-medium item or a
   behavior change outside a T-large lane.
2. Step 1 — Clarify. Inputs: the parent Spec and its behavior contract, the
   target area, the repository at HEAD. Map modules, callers, data flow, tests,
   and impact radius; every load-bearing claim carries `file:line` evidence;
   record unknowns, never invent an import edge. With the Serena MCP installed,
   load `../serena/SKILL.md` and query symbols and references before broad file
   reads; otherwise file reads + grep. Record `tool: serena` or
   `fallback: file reads + grep`.
3. Judge the 12 dimensions as **keep**, **change**, or **N/A + reason**, then
   write `## Refactor brief` in the parent Spec.

| # | Dimension | Question | Brief entry |
|---|---|---|---|
| 1 | External behavior and contract | What must not change? | Invariants + characterization tests |
| 2 | Code structure | What obstructs change? | Target shape |
| 3 | Responsibility allocation | Misplaced or overloaded units? | Responsibility moves |
| 4 | Dependency relations | Hidden, cyclic, wrong-way? | Dependency changes |
| 5 | Abstraction and interfaces | Leaks or misfits? | Interface changes |
| 6 | Duplication and variation points | Merge vs. vary? | Consolidation and seams |
| 7 | Readability and cognitive load | Cross-module jumps? | Readability actions |
| 8 | Module boundaries and architecture | Wrong boundaries? | Boundary changes |
| 9 | Test maintainability | Brittle, duplicated, slow? | Test refactor strategy |
| 10 | Internal API and data representation | Awkward APIs or shapes? | API and data changes |
| 11 | Change cost and impact radius | Callers and batches? | Scope and order |
| 12 | Risk and validation strategy | Risks; verification? | Risk and validation plan |

4. Brief sections: goal / non-goals; behavior contract; scope and target
   structure; dimension findings; batch plan; test strategy; risks, rollback,
   impact radius. Gate: all 12 dimensions concluded, behavior contract
   explicit, every batch independently verifiable, no load-bearing unknown.
5. Step 2 — Refactor. Record the Behavior baseline; add characterization or
   regression tests first, fixing current behavior; the baseline must be green.
6. One structural intent per batch; multi-caller seams use
   expand -> migrate -> contract, single-caller changes may replace in place.
   After every batch run the focused tests and the full suite; public behavior
   and public assertions stay unchanged.
7. Run `osp-code-review` with the refactor lens on every structural batch. A
   behavior change stops the batch: it belongs to the Feature/Bug final batch.
8. Acceptance: baseline verify
   (`../osp-integrated-acceptance/references/baseline.md`) plus the structure
   goal; a one-way target goes through `../osp-architecture-design/SKILL.md`.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Brief gate: Procedure step 4. Batch gate: baseline green, no observable
  behavior change, characterization tests pin current behavior, refactor lens
  has no open Blocker/High.

## Stop

- No behavior change, defect fix, new dependency, or drive-by cleanup.
- No standalone refactor type, branch, or merge; no child Ks — one parent Spec
  and one parent branch. A one-way target still goes through
  `osp-architecture-design`.
- Never self-accept.