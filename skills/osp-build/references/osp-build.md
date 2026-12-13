# OSP Build

## Purpose

Turn one Spec into a hardened, reviewable result. The Spec is the sole source of
truth for scope and acceptance; `references/execution-discipline.md` governs
every code step. Nothing here overrides the execution rules.

The implementation stage stops at **`built` / `review`**. Review, merge, and
acceptance are separate gates; this skill never marks the work `done` and never
pushes.

## When to use / when not

Use when the user delegates one feature, a feature-sized slice, a bug fix, a
behavior change, or a behavior-preserving refactor, including a bare issue link.

A Spec split into multiple tickets uses `osp-implement-spec`, which calls this
skill per ticket. Do not use `osp-build` for obvious, low-risk mechanical work:
ignore-file edits, typo-only, formatting-only, or configuration hygiene. Do not
take over the user's own interactive edits or version-control operations that
only record existing work.

## Inputs

- The active Spec `docs/specs/<yyyy-mm-dd>-<slug>.md`.
- `docs/sad/08_crosscutting_concepts.md` (naming, formatting, prohibitions) and
  `docs/sad/05_building_block_view.md` plus its ADRs (invariants).
- `docs/trd/<date>-<change>.md` when present; `docs/CONTEXT.md` when it exists;
  `docs/prd/<yyyy-mm-dd>-p<n>.md` when the Spec traces to a PRD.
- `.osp/plan.md`, the board row in `.osp/kanban.md`, and
  `.osp/capabilities.md`.
- `skills/serena/SKILL.md` when symbol-level location or change planning helps;
  the Serena MCP is optional, the fallback is file reads + grep, and all edits
  stay in the normal file editor.

## Ready for development standard

A Spec is ready when every criterion is **actionable** (a concrete file,
behavior, or command), **logical** (dependency-ordered), **testable** (checkable
`- [ ]` with observable evidence), **complete** (no placeholders or `TBD`),
**sufficient** (no unresolved requirement, dependency, or implementation gap),
and **coherent** (no internal contradiction or unresolved ambiguity). If not
ready, stop and run `skills/osp-board/references/osp-sprint-planning.md`; do not
guess missing criteria.

## Route sizing

| Route | Trigger | Behavior |
|---|---|---|
| One-shot | ≤100 LOC and ≤5 simple files | Compact plan in `.osp/plan.md`; implement in the same session; no separate plan-approval gate; review afterward |
| Full | >100 LOC, >5 non-mechanical files, or a cross-module change | Written plan with a code map, design notes, and acceptance; approval before code; implementation may run in a clean subagent |

The Spec readiness gate applies to both routes. One-shot never skips the Spec or
the evidence gate. If the work grows past the threshold, switch to full and ask
for approval before continuing.

## Parent-branch mode

When the Spec or plan carries `parent: K<n>`, this is a child of a T-large
parent:

- Resolve the parent Spec and the parent branch (`feat/K<n>-<slug>`,
  `fix/K<n>-<slug>`, or `mvp/K<n>-<slug>`). If either is missing, stop and ask
  the worker lead; do not invent a branch.
- Do not commit; report the child's files and evidence. The worker lead commits
  the post-review batch on the parent branch. Do not create a child branch, a
  worktree, or a per-child merge.
- After the child, run the parent's verification: the Bug baseline `verify` for
  a Bug parent, or the project's documented verification for a Feature parent.
  A child that breaks it is not done.
- Report the child's files and evidence; the worker lead records the batch
  commit range and the parent child index. Return the parent to `review`. Never
  set `done`, merge, or push.

## Refactor lane mode

In the T-large Feature/Bug refactor lane, the loop changes:

- There is no RED for new behavior. Start from the recorded `## Behavior
  baseline` and verify it before the first edit.
- Every step is structure-only: no public behavior change, no defect fix, no
  new dependency.
- Run the baseline after every batch; a batch that breaks it is not done.
- Tests may move to the new seam, but public-behavior assertions must not
  change. If an assertion must change, stop and re-triage to Feature.
- Follow the parent Spec's `## Refactor brief` and its expand/migrate/contract
  batch plan; one batch at a time.

## Procedure

### 1. Route to the Spec

Stop at the first that identifies the target: an explicit Spec path in the
request; a clear reference in recent conversation; an active `doing` row in
`.osp/kanban.md` (confirm it is the intended task); active Specs with
`Status: draft` or `active` (list them and ask which to resume or whether to
start new work). If no Spec exists, scaffold one with `osp-spec` and fill its
criteria before writing code. Freeform intent is not permission to skip the
Spec.

### 2. Check scope and baseline

Run the single-goal test: would two parts ship, be reviewed, and be merged
independently? If yes, present the split and let the user choose split or keep
all. Never split cross-layer details of one user goal.

Record `git rev-parse HEAD` verbatim. Do not run version-control operations
beyond reading state.

### 3. Plan the steps

- Read the conventions, architecture, `docs/CONTEXT.md`, and the relevant ADRs
  before opening an editor.
- Investigate the code and write down the files, symbols, what to reuse, and
  what must not change. Do not ask the user what the repository can answer.
- Break the work into steps that each add one runnable capability and map to one
  or more criteria.
- Write the step list and mirrored criteria into `.osp/plan.md`; on the full
  route, add a code map, design notes, and acceptance.
- Ensure the board row exists and is `doing`; append a backlog row when missing.
- Full route: present the plan and wait for approval. One-shot: present the
  compact plan and proceed; no intermediate approvals after the plan.

### 4. Implement, one step at a time, red before green

The loop is test-driven; this skill owns the loop and its rules.
`references/osp-tdd.md` owns the test-quality contract (what a good test is,
seams, anti-patterns). Before writing tests, write down the seams under test and
confirm them with the client; no test at an unconfirmed seam.

For each step, take one vertical slice:

1. **Red** — write the failing test first and show the red output.
2. **Green** — write only enough code to pass it; no extra features, no
   drive-by cleanup.
3. **Show** — show the green run, then stop before the next slice.

Rules: red before green (never write tests after the fact and call it TDD); one
seam, one test, one minimal implementation per cycle (never write all tests
first); a criterion stays open until red and green are both shown; no
refactoring while red — structure work belongs to review or the T-large refactor
lane; in refactor lane mode, skip Red and use the behavior baseline.

Report the step in the execution-discipline format
(`references/execution-discipline.md`, "Output format for every step").

### 5. Verify against the Spec

- Run typechecking regularly, single test files regularly, and the full suite at
  the end (`uv run pytest`, `node --test`, or the project's documented
  commands, unchanged).
- Build a criterion-to-evidence table: each criterion, the command or
  observation, and the result.
- Audit behavior coverage: every branch, input case, or edge case the Spec lists
  must be covered by a test that ran and passed. A skipped, filtered, or unrun
  test counts as missing.
- If a test and the Spec disagree, never edit the expectation to match the code.
  Fix the code, or stop and ask the user when the Spec is ambiguous.
- Do not claim done on the strength of "it should work".

### 6. Review and triage

Run self-review plus `skills/osp-code-review/SKILL.md` with the Spec as the
claims input. When a subagent is available, use an independent review subagent
so the implementer does not review its own diff.

Triage: decision-needed findings → the user decides; in-change findings → the
smallest correct fix; pre-existing or out-of-scope findings → defer to the board
backlog or the Spec's deferred list; a finding that exposes a plan flaw or a
missing requirement → return to the plan and fix it there, not with a diff
patch. At most five review loops; beyond that, stop and escalate.

After patches, re-run the affected tests and rebuild the criterion-to-evidence
table.

### 7. Close out

1. Check off every criterion in the Spec and `.osp/plan.md` that is actually
   verified.
2. Report the Spec's write-back needs (the set is owned by `osp-propagate`: new
   decision → ADR; conventions/architecture → SAD views + change TRD; structure
   → module-map refresh). The worker lead assigns the writer.
3. Report the stage result; the worker lead sets the board row to `review` (or
   the plan's `built` state). Do not set `done`; review, merge, and acceptance
   close the item.
4. If `parent: K<n>` is present, report the child's files/evidence and the
   parent verification result; the parent returns to `review`.
5. If a human-only step blocks completion (credentials, CI secrets, a
   third-party dashboard, a one-off migration), invoke `osp-wizard`; do not fake
   the step.
6. Report one short summary: what changed, verification, review outcome,
   deferred items, and the `built`/`review` state. Do not commit or push; the
   worker lead owns the post-review batch.

## Execution model

- L0 with subagents: exploration and independent review use subagents; a
  bounded implementation subagent may implement one sequential step, one writer
  per workspace.
- L0 without subagents: the main engineer implements; the gates stay the same.
- L1: the item owns one worktree; no per-ticket merge and no per-role branch.
- Subagent briefs are bounded: what to read, what to change, the acceptance, and
  the forbidden actions. Communicate through pointers to the Spec, plan, and
  commits.

## Failure strategies

Reason codes and hook blocks are owned by
`references/execution-discipline.md` and `/osp-why`.

- Missing or thin Spec: say what is missing and route to readiness; do not
  invent.
- Test cannot go green after a genuine attempt: report the failing output and
  the cause, not a workaround.
- Review does not converge after five loops: stop and escalate.
- Pre-existing bug outside the change: defer to the board; do not fix it here.
- Step-size or user-insistence failures follow
  `references/execution-discipline.md`.

## Done and evidence

Done for this stage means the Spec criteria are verified and the board row is
`review` / the plan is `built`; the work item is not `done`.

Show: the red output for each behavior that needed a new test; the green run
with counts; the criterion-to-evidence table; the review findings and their
resolution; deferred items; in parent-branch mode the child's files/evidence and
the parent verification result; the final `.osp/kanban.md` row state (`review`)
and plan state (`built`).

## Boundaries

- No `done`, no push, no remote operations unless the user asks; acceptance is a
  separate gate.
- No speculative refactors, abstractions, or files outside the Spec's scope.
