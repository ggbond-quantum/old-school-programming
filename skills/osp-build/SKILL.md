---
name: osp-build
description: '[Design & refactoring] Turn a Spec into verified code in small steps with test-driven development (red, green, one vertical slice), including multi-ticket frontiers and end-to-end test generation; stop at built/review. Not for acceptance.'
---

# OSP Build

Turn one Spec into verified, reviewed code; stop at `built`/`review`, never `done`.

## Trigger

- Delegated feature, feature-sized slice, bug fix, behavior change, or behavior-preserving refactor, including a bare issue link.
- A Spec split into multiple tickets: call this skill per ticket via `references/implement-spec.md`.
- Not for acceptance, obvious low-risk mechanical work (ignore-file edits, typo-only, formatting-only, configuration hygiene), the user's own interactive edits, or version-control operations that only record existing work.

## Procedure

The Spec is the sole source of truth for scope and acceptance; `references/execution-discipline.md` governs every code step. The stage stops at **`built` / `review`**; review, merge, and acceptance are separate gates.

1. **Gather inputs**: the active Spec `docs/specs/<yyyy-mm-dd>-<slug>.md`; `docs/sad/08_crosscutting_concepts.md` (naming, formatting, prohibitions) and `docs/sad/05_building_block_view.md` plus its ADRs (invariants); `docs/trd/<date>-<change>.md` when present; `docs/CONTEXT.md`; `docs/prd/<yyyy-mm-dd>-p<n>.md` when the Spec traces to a PRD; `.osp/plan.md`, the `.osp/kanban.md` row, `.osp/capabilities.md`. Use `../serena/SKILL.md` for symbol-level location, edits, or diagnostics when it helps; Serena MCP is optional, the fallback is file reads + grep, and edits may use Serena or the normal file editor.
2. **Check readiness**: every criterion is **actionable** (concrete file, behavior, or command), **logical** (dependency-ordered), **testable** (checkable `- [ ]` with observable evidence), **complete** (no placeholders or `TBD`), **sufficient** (no unresolved requirement, dependency, or implementation gap), and **coherent** (no internal contradiction or unresolved ambiguity). If not ready, stop and run `../osp-board/references/sprint-planning.md`; do not guess missing criteria.
3. **Route sizing**: One-shot = ≤100 LOC and ≤5 simple files: compact plan in `.osp/plan.md`, implement in the same session, no separate plan-approval gate, review afterward. Full = >100 LOC, >5 non-mechanical files, or a cross-module change: written plan with a code map, design notes, and acceptance; approval before code; implementation may run in a clean subagent. Both routes pass the readiness gate; one-shot never skips the Spec or evidence gate. If the work grows past the threshold, switch to full and ask for approval before continuing.
4. **Route to the Spec**: stop at the first match: explicit Spec path in the request; clear reference in recent conversation; active `doing` row in `.osp/kanban.md` (confirm it is the intended task); active Specs with `Status: draft` or `active` (list them and ask which to resume or whether to start new work). If none exists, scaffold one with `osp-spec` and fill its criteria before writing code. Freeform intent is not permission to skip the Spec.
5. **Scope and baseline**: run the single-goal test — would two parts ship, be reviewed, and be merged independently? If yes, present the split and let the user choose split or keep all; never split cross-layer details of one user goal. Record `git rev-parse HEAD` verbatim; do not run version-control operations beyond reading state.
6. **Plan the steps**: read conventions, architecture, `docs/CONTEXT.md`, and relevant ADRs before opening an editor; investigate code and write down files, symbols, what to reuse, and what must not change (do not ask the user what the repository can answer); break work into steps that each add one runnable capability and map to one or more criteria; write the step list and mirrored criteria into `.osp/plan.md` (full route adds code map, design notes, acceptance); ensure the board row exists and is `doing` (append a backlog row when missing). Full route: present the plan and wait for approval; one-shot: present the compact plan and proceed with no intermediate approvals after the plan.
7. **Implement red before green**: `references/tdd.md` owns the test-quality contract (what a good test is, seams, anti-patterns); before writing tests, write down the seams under test and confirm them with the client; no test at an unconfirmed seam. Per step take one vertical slice: **Red** — failing test first, show red output; **Green** — only enough code to pass, no extra features, no drive-by cleanup; **Show** — show the green run, then stop before the next slice. Rules: red before green (never write tests after the fact and call it TDD); one seam, one test, one minimal implementation per cycle (never write all tests first); a criterion stays open until red and green are both shown; no refactoring while red — structure work belongs to review or the T-large refactor lane. In refactor lane mode, skip Red and use the behavior baseline. Report the step in the execution-discipline format (`references/execution-discipline.md`, "Output format for every step").
8. **Verify against the Spec**: run typechecking regularly, single test files regularly, and the full suite at the end (`uv run pytest`, `node --test`, or the project's documented commands, unchanged). Build a criterion-to-evidence table: each criterion, the command or observation, and the result. Audit behavior coverage: every branch, input case, or edge case the Spec lists must be covered by a test that ran and passed; skipped, filtered, or unrun tests count as missing. If a test and the Spec disagree, never edit the expectation to match the code — fix the code, or stop and ask when the Spec is ambiguous. Do not claim done on "it should work".
9. **Review and triage**: run self-review plus `../osp-code-review/SKILL.md` with the Spec as the claims input; when a subagent is available, use an independent review subagent so the implementer does not review its own diff. Triage: decision-needed findings → the user decides; in-change findings → the smallest correct fix; pre-existing or out-of-scope findings → defer to the board backlog or the Spec's deferred list; a finding exposing a plan flaw or missing requirement → return to the plan and fix it there, not with a diff patch. At most five review loops; beyond that, stop and escalate. After patches, re-run affected tests and rebuild the criterion-to-evidence table.
10. **Close out**: check off every verified criterion in the Spec and `.osp/plan.md`. Report write-back needs (the set is owned by `osp-propagate`: new decision → ADR; conventions/architecture → SAD views + change TRD; structure → module-map refresh); the worker lead assigns the writer. Report the stage result; the worker lead sets the board row to `review` (or the plan's `built` state); never `done`. If `parent: K<n>` is present, report the child's files/evidence and parent verification result; the parent returns to `review`. If a human-only step blocks completion (credentials, CI secrets, a third-party dashboard, a one-off migration), record the manual step and open an attention ticket (`../osp-attention/SKILL.md`) for a human; do not fake the step. Report one short summary: what changed, verification, review outcome, deferred items, and the `built`/`review` state. Do not commit or push; the worker lead owns the post-review batch.

### Execution model

- Orca is the only execution transport: the item owns one worktree; no per-ticket merge and no per-role branch. If Orca is unavailable, report the blocker and stop.
- Exploration and independent review use subagents; a bounded implementation subagent may implement one sequential step, one writer per workspace. Subagent briefs are bounded: what to read, what to change, the acceptance, and forbidden actions; communicate through pointers to the Spec, plan, and commits.

### Parent-branch mode

When the Spec or plan carries `parent: K<n>`, it is a child slice of a parent
item (T-medium, T-large, or MVP). The slice session model — one slice, one
fresh engineer window in the item worktree, serial — is owned by
`../osp-tickets/SKILL.md`. Execution steps:

- Resolve the parent Spec and the parent branch (`feat/K<n>-<slug>`, `fix/K<n>-<slug>`, or `mvp/K<n>-<slug>`); if either is missing, stop and ask the worker lead; do not invent a branch.
- Do not commit; report the child's files and evidence. The worker lead commits the post-review batch on the parent branch. Do not create a child branch, a worktree, or a per-child merge.
- After the child, run the parent's verification: the Bug baseline `verify` for a Bug parent, or the project's documented verification for a Feature parent; a child that breaks it is not done.
- Report the child's files and evidence; the worker lead records the batch commit range and the parent child index. Return the parent to `review`. Never set `done`, merge, or push.

### Refactor lane mode

In the T-large Feature/Bug refactor lane:

- No RED for new behavior. Start from the recorded `## Behavior baseline` and verify it before the first edit.
- Every step is structure-only: no public behavior change, no defect fix, no new dependency.
- Run the baseline after every batch; a batch that breaks it is not done.
- Tests may move to the new seam, but public-behavior assertions must not change; if an assertion must change, stop and re-triage to Feature.
- Follow the parent Spec's `## Refactor brief` and its expand/migrate/contract batch plan, one batch at a time.

### Failure strategies

Reason codes and hook blocks are owned by `references/execution-discipline.md` and `/osp-why`. Missing or thin Spec: say what is missing and route to readiness; do not invent. Test cannot go green after a genuine attempt: report the failing output and cause, not a workaround. Review does not converge after five loops: stop and escalate. Pre-existing bug outside the change: defer to the board; do not fix it here. Step-size or user-insistence failures follow `references/execution-discipline.md`.

### Done and evidence

Done for this stage means the Spec criteria are verified and the board row is `review` / the plan is `built`; the work item is not `done`. Show: the red output for each behavior that needed a new test; the green run with counts; the criterion-to-evidence table; the review findings and their resolution; deferred items; in parent-branch mode the child's files/evidence and parent verification result; the final `.osp/kanban.md` row state (`review`) and plan state (`built`).

## Recipes

| Recipe | Read when |
|---|---|
| `references/execution-discipline.md` | Every code step; step output format, reason codes, hook blocks |
| `references/implement-spec.md` | A Spec is split into multiple tickets; per-ticket loop and worker lead |
| `references/qa-generate-e2e-tests.md` | Generating end-to-end regression tests for implemented behavior |
| `references/tdd.md` | Writing tests; test-quality contract, seams, anti-patterns |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Spec readiness gate (`actionable`, `logical`, `testable`, `complete`, `sufficient`, `coherent`) applies to both routes; one-shot still requires the Spec and the evidence gate.
- Fast feedback while coding (typecheck, single test files), full suite before review; every criterion mapped to observed evidence.
- Evidence to show: red/green output, criterion-to-evidence table, behavior-coverage audit, review findings and resolution, deferred items, parent verification in parent-branch mode, final kanban row `review` and plan `built`.
- Never set `done`; review, merge, and acceptance close the item.

## Stop

- No `done`, no push, no remote operations unless the user asks; acceptance is a separate gate.
- No speculative refactors, abstractions, or files outside the Spec's scope.
- Not for obvious low-risk mechanical work, the user's own interactive edits, or version-control operations that only record existing work.
- Never self-accept.
