---
name: osp-build
description: '[Design & refactoring] Turn a Spec into verified code in small steps with test-driven development (red, green, one vertical slice), including multi-ticket frontiers and end-to-end test generation; stop at built/review. Not for acceptance.'
---

# OSP Build

Turn one Spec into verified, reviewed code; stop at `built`/`review`, never `done`.

## Trigger

- Delegated feature, feature-sized slice, bug fix, behavior change, or behavior-preserving refactor, including a bare issue link.
- A Spec split into multiple tickets: call this skill per ticket via `references/implement-spec.md`.
- Not for acceptance, low-risk mechanical work (ignore-file, typo-only, formatting-only, configuration hygiene), the user's own edits, or version-control operations that only record existing work.

## Procedure

The Spec is the sole source of truth for scope and acceptance; `references/execution-discipline.md` governs every code step. Review, merge, and acceptance are separate gates.

1. **Gather inputs**: the active Spec (`docs/specs/<yyyy-mm-dd>-<slug>.md`), including its `## UI design` section when present; SAD conventions and invariants (`docs/sad/08_crosscutting_concepts.md`, `docs/sad/05_building_block_view.md` plus its ADRs); the change TRD, `docs/CONTEXT.md`, and the PRD when present; `.osp/plan.md`, the `.osp/kanban.md` row, `.osp/capabilities.md`. `../serena/SKILL.md` helps symbol-level work; Serena MCP is optional, the fallback is file reads + grep.
2. **Check readiness**: every criterion is **actionable** (concrete file/behavior/command), **logical** (dependency-ordered), **testable** (checkable `- [ ]` with observable evidence), **complete** (no placeholders or `TBD`), **sufficient** (no unresolved requirement or gap), and **coherent** (no contradiction or ambiguity). If not ready, stop and run `../osp-board/references/sprint-planning.md`; never guess missing criteria.
3. **Route sizing**: One-shot = ≤100 LOC and ≤5 simple files: compact `.osp/plan.md` plan, same-session implementation, review afterward. Full = >100 LOC, >5 non-mechanical files, or cross-module: written plan (code map, design notes, acceptance), approval before code, may run in a clean subagent. Both routes pass readiness; one-shot never skips the Spec or evidence gate. Growth past the threshold switches to full and asks approval.
4. **Route to the Spec**: first match wins: explicit Spec path; clear recent-conversation reference; the active `doing` row in `.osp/kanban.md` (confirm intent); Specs with `Status: draft` or `active` (list and ask). If none exists, scaffold with `osp-spec` before code; freeform intent never skips the Spec.
5. **Scope and baseline**: single-goal test — could two parts ship, be reviewed, and merge independently? If yes, offer the split and let the user choose; never split cross-layer details of one goal. Record `git rev-parse HEAD` verbatim; no version-control writes.
6. **Plan the steps**: read conventions, architecture, `docs/CONTEXT.md`, and ADRs first; investigate code and record files, symbols, reuse, and what must not change (ask the repository, not the user). Each step adds one runnable capability mapped to criteria; write steps and mirrored criteria into `.osp/plan.md`; ensure the board row is `doing`. Full route: wait for plan approval; one-shot: proceed after the compact plan.
7. **Implement**: run the implementation method for the calling type per "Consumer modes" — the dispatch key is the calling lane/stage, not the Spec template; read the matching reference before the first test. `references/tdd.md` owns the test-quality contract. Report each step per `references/execution-discipline.md` ("Output format for every step").
8. **Verify against the Spec**: typecheck and single test files regularly, full suite at the end (`uv run pytest`, `node --test`, or documented commands, unchanged). Build the criterion-to-evidence table: criterion, command or observation, result. Every branch, input, or edge case the Spec lists needs a test that ran and passed; skipped, filtered, or unrun tests count as missing. On test–Spec disagreement, fix the code or ask — never edit the expectation to match the code.
9. **Review and triage**: self-review plus `../osp-code-review/SKILL.md` with the Spec as claims input; independent review subagent when available. Decision-needed → the user decides; in-change → smallest correct fix; pre-existing/out-of-scope → board backlog or the Spec's deferred list; a plan flaw → fix the plan, not a diff patch. At most five review loops, then escalate. After patches, re-run affected tests and rebuild the evidence table.
10. **Close out**: check off verified criteria in the Spec and `.osp/plan.md`. Report write-back needs (owned by `osp-propagate`: decision → ADR; conventions/architecture → SAD views + change TRD; structure → module-map refresh). The worker lead sets the row to `review` (plan `built`), never `done`. With `slice_of: K<n>`, also report the slice's files/evidence and item verification. A human-only blocker (credentials, CI secrets, dashboard, migration) gets a recorded manual step and an attention ticket (`../osp-attention/SKILL.md`), never a faked step. Do not commit or push; the worker lead owns the post-review batch.

### Execution model

- Orca is the only execution transport: one worktree per item, no per-ticket merge, no per-role branch; if Orca is unavailable, report the blocker and stop.
- Exploration and independent review use subagents; a bounded implementation subagent takes one sequential step, one writer per workspace; briefs are bounded (inputs, changes, acceptance, forbidden actions) and communicate via pointers.

### Item-branch mode

With `slice_of: K<n>` the work is a slice of an item (T-medium,
T-large, or MVP); the slice session model belongs to `../osp-tickets/SKILL.md`.

- Resolve the item Spec and the item branch (`feat/K<n>-<slug>`, `fix/K<n>-<slug>`, or `mvp/K<n>-<slug>`); if either is missing, ask the worker lead — never invent a branch.
- No commit, no slice branch, no worktree, no per-slice merge; report files and evidence, and the worker lead commits the post-review batch on the item branch.
- Run the item's verification after the slice: the Bug baseline `verify` for a Bug item, the documented verification for a Feature item; a slice that breaks it is not done.
- The worker lead records the batch commit range and slice index; the item returns to `review` — never `done`, merge, or push.

### Consumer modes

The TDD loop serves four consumers; the dispatch key is the calling lane/stage, not the Spec template. Concrete steps live in the mode references; stage facts (gates, human budget, routing) live in the lane files.

- **Feature** (`references/implement-feature.md`): Red = the Spec's new capability is absent; expectations come from the Feature Spec.
- **Bug** (`references/implement-bug.md`): Red = the recorded failure signature reproduces; root cause before GREEN; expectations come from the existing behavior contract.
- **Refactor** (`references/implement-refactor.md`): Red skipped; the `## Behavior baseline` guards structure-only expand/migrate/contract batches.
- **Experiment instrument** (`references/implement-experiment-instrument.md`): Red = a known-answer test detects a seeded failure; determinism check; no product code.

### Failure strategies

Reason codes/hook blocks: `references/execution-discipline.md`, `/osp-why`. Thin Spec → readiness, never invention. Test stuck red after a genuine attempt → report output and cause, no workaround. Review past five loops → escalate. Pre-existing bug → board backlog.

### Done and evidence

Criteria verified, board row `review`, plan `built` — not `done`. Show red output per new test, green counts, the criterion-to-evidence table, review resolutions, deferred items, and (item-branch mode) slice evidence plus item verification.

## Recipes

| Recipe | Read when |
|---|---|
| `references/execution-discipline.md` | Every code step; step output format, reason codes, hook blocks |
| `references/implement-spec.md` | A Spec is split into multiple tickets; per-ticket loop and worker lead |
| `references/qa-generate-e2e-tests.md` | Generating end-to-end regression tests for implemented behavior |
| `references/tdd.md` | Writing tests; test-quality contract, seams, anti-patterns |
| `references/implement-feature.md` | Feature lane or T-large behavior ticket; Red as absent capability |
| `references/implement-bug.md` | Bug lane or T-large fix ticket; reproduce, root cause, smallest fix |
| `references/implement-refactor.md` | T-large structural batches; baseline instead of Red |
| `references/implement-experiment-instrument.md` | Experiment instrument stage; known-answer test, determinism, no product code |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Readiness gate on both routes; fast feedback while coding, full suite before review.
- Evidence: red/green output, criterion-to-evidence table, coverage audit, review resolutions, deferred items, item verification in item-branch mode.
- Never set `done`; review, merge, and acceptance close the item.

## Stop

- No `done`, push, or remote operations unless the user asks; acceptance is a separate gate.
- No speculative refactors, abstractions, or files outside the Spec's scope.
- Never self-accept.