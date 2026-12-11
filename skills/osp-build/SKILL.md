---
name: osp-build
description: '[Design & refactoring] Turn a Spec into working, verified code in small runnable steps, with a failing test first and an independent review, then stop at built/review for the separate merge and acceptance gates; for a multi-ticket Spec, build the blocked_by frontier and run bounded implementer subagents. Use when the user delegates one change or a Spec with multiple tickets or slices. Not for architecture design or accepting the result.'
---

# OSP Build

## Purpose

Turn one Spec into a hardened, reviewable result. The Spec is the sole source of
truth for scope and acceptance; `skills/old-school-programming/SKILL.md` governs
every code step. Nothing here overrides the old-school rules.

The implementation stage stops at **`built` / `review`**. Review, merge, and
acceptance are separate gates; this skill never marks the work `done` and never
pushes.

## When to use / when not

Use when the user delegates one feature, a feature-sized slice, a bug fix, a
behavior change, or a behavior-preserving refactor, including a bare issue
link.

For a Spec split into multiple tickets, use `osp-implement-spec`; it can call
this skill per ticket. Do not use `osp-build` for obvious, low-risk mechanical
work: ignore-file edits, typo-only, formatting-only, or configuration hygiene. Do
not take over the user's own interactive edits or version-control operations
that only record existing work.

## Inputs

- The active Spec: `docs/specs/<yyyy-mm-dd>-<slug>.md`.
- `docs/sad/08_crosscutting_concepts.md` — binding for naming, formatting, and
  prohibitions.
- `docs/sad/05_building_block_view.md` and the ADRs it cites — binding
  invariants.
- `docs/trd/<date>-<change>.md` when present — the change's technical
  requirements.
- `docs/CONTEXT.md` if it exists — domain vocabulary for test and interface
  names.
- `docs/prd/<...>/features.md` when the Spec traces to a PRD.
- `.osp/plan.md` and the board row in `.osp/kanban.md`.
- `.osp/capabilities.md` for subagent capability.
- `skills/serena/SKILL.md` when symbol-level location or change planning helps;
  the Serena MCP is optional, the fallback is file reads + grep, and all edits
  stay in the normal file editor.

## Ready for development standard

A Spec is ready when every criterion is:

- **Actionable** — a concrete file, behavior, or command.
- **Logical** — ordered by dependency.
- **Testable** — checkable `- [ ]` with observable evidence.
- **Complete** — no placeholders or `TBD`.
- **Sufficient** — no unresolved requirement, dependency, or implementation gap.
- **Coherent** — no internal contradiction or unresolved ambiguity.

If it is not ready, stop and run `skills/osp-board/references/osp-sprint-planning.md`; do not
guess missing criteria.

## Route sizing

Choose the smallest safe route after the readiness gate:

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

## Refactor mode

When the board row's type is `refactor`, the loop changes:

- There is no RED for new behavior. Start from the recorded `## Behavior
  baseline` and verify it before the first edit.
- Every step is structure-only: no public behavior change, no defect fix, no
  new dependency.
- Run the baseline after every batch; a batch that breaks it is not done.
- Tests may move to the new seam, but public-behavior assertions must not
  change. If an assertion must change, stop and re-triage to Feature.
- Follow the Refactor Spec's expand/migrate/contract batch plan; one batch at a
  time.

## Procedure

### 1. Route to the Spec

Work through these in order; stop at the first that identifies the target:

1. An explicit Spec path in the request.
2. A clear reference in recent conversation.
3. An active `doing` row in `.osp/kanban.md`; confirm it is the intended task.
4. Active Specs with `Status: draft` or `active`; list them and ask which to
   resume or whether to start new work.

If no Spec exists, scaffold one with `/osp-doc spec` and fill its criteria before
writing code. Freeform intent is not permission to skip the Spec.

### 2. Check scope and baseline

Run the single-goal test: would two parts ship, be reviewed, and be merged
independently? If yes, present the split and let the user choose split or keep
all. Never split cross-layer details of one user goal.

Record the starting point exactly: `git rev-parse HEAD`. Report the full hash and
keep it verbatim. Do not run version-control operations beyond reading state.

### 3. Plan the steps

- Read the conventions, architecture, `docs/CONTEXT.md`, and the relevant ADRs
  before opening an editor.
- Investigate the code and write down the files, symbols, what to reuse, and what
  must not change. Do not ask the user what the repository can answer.
- Break the work into steps that each add one runnable capability and map to one
  or more criteria.
- Write the step list and the mirrored criteria into `.osp/plan.md`. On the full
  route, add a code map, design notes, and acceptance to the plan.
- Ensure the board row exists and its status is `doing`; append a backlog row
  when missing, then change the status cell.
- On the full route, present the plan and wait for approval. On the one-shot
  route, present the compact plan and proceed; no intermediate approvals after
  the plan.

### 4. Implement, one step at a time

Use `osp-tdd` as the test reference. Before writing tests, write down the seams
under test and confirm them with the client; no test at an unconfirmed seam.

In refactor mode, replace the red-first rule with the behavior baseline: verify
the baseline before the step and after the step, and keep the diff structure-only.

For each step deliver only that step, with the three essentials:

1. **What this step does** — one sentence.
2. **What the new code does** — block by block, in plain language; one sentence
   for every new term.
3. **What a successful run should show** — the observable result.

Rules for the loop: `osp-tdd` owns the red → green rules (red before green, one
vertical slice at a time, show the red output, no refactoring while red) and the
anti-patterns; consult it before and during the loop. Build adds its step
discipline:

- Green means the smallest change that passes: no extra features, no drive-by
  cleanup.
- One error at a time: fix the current error before adding anything.
- Never rewrite working code or rename used variables without cause; basic
  readable syntax first; understandability beats brevity.
- Stop before the next step and let the user confirm the run.

Keep a criterion open until you can show the evidence that closes it.

### 5. Verify against the Spec

- Run typechecking regularly, single test files regularly, and the full suite at
  the end: `uv run pytest` and `node --test` (or the project's documented
  commands, unchanged).
- Build a criterion-to-evidence table: each criterion, the command or
  observation, and the result.
- Audit behavior coverage: every branch, input case, or edge case the Spec lists
  must be covered by a test that ran and passed. A test that exists but was
  skipped, filtered, or did not run counts as missing.
- If a test and the Spec disagree, never edit the expectation to match the code.
  Fix the code, or stop and ask the user when the Spec itself is ambiguous.
- Do not claim done on the strength of "it should work".

### 6. Review and triage

Run self-review plus `skills/osp-code-review/SKILL.md` with the Spec as the claims
input. When a subagent is available, use an independent review subagent so the
implementer does not review its own diff.

Apply triage:

- Decision-needed findings: the user decides.
- In-change findings: apply the smallest correct fix.
- Pre-existing or out-of-scope findings: defer to the board backlog or the Spec's
  deferred list; do not fix them here.
- A finding that exposes a flaw in the plan or a missing requirement: return to
  the plan and fix it there, not with a diff patch.
- At most five review loops; beyond that, stop and escalate to the user.

After patches, re-run the affected tests and rebuild the criterion-to-evidence
table.

### 7. Close out

1. Check off every criterion in the Spec and in `.osp/plan.md` that is actually
   verified.
2. Report the Spec's write-back needs (the set is owned by `osp-propagate`:
   new decision → ADR; conventions/architecture → SAD views + change TRD;
   structure → module-map refresh). The worker lead assigns the writer.
3. Report the stage result; the worker lead sets the board row to `review` (or
   the plan's `built` state). Do not set `done`; review, merge, and acceptance
   close the work item.
4. If `parent: K<n>` is present, report the child's files/evidence and the
   parent verification result; the parent returns to `review`.
5. If a human-only step blocks completion (credentials, CI secrets, a third-party
   dashboard, a one-off migration), invoke `osp-wizard`; do not fake the step.
6. Report one short summary: what changed, the verification result, the review
   outcome, deferred items, and the `built`/`review` state. Do not commit or
   push; the worker lead owns the post-review batch.

## Execution model

- L0 with subagents: exploration and independent review use subagents; a
  bounded implementation subagent may implement one sequential step, one writer
  per workspace.
- L0 without subagents: the main engineer implements; the gates stay the same.
- L1: the item owns one worktree; no per-ticket merge and no per-role branch.
- Subagent briefs are bounded: what to read, what to change, the acceptance, and
  the forbidden actions. Communicate through pointers to the Spec, plan, and
  commits.

## Hook blocks

`OSP_OUT_OF_SCOPE`, `OSP_DEPS_NEED_APPROVAL`, `OSP_UNREQUESTED_HASH`, and
`OSP_EVIDENCE_GATE` are not errors. Relay the reason code and the resolution path
(`/osp-why`), and widen scope only through the user's decision (`/osp-arm`). Never
bypass a block silently.

## Failure strategies

- Missing or thin Spec: say what is missing and route to readiness; do not
  invent.
- Test cannot go green after a genuine attempt: report the failing output and the
  cause, not a workaround.
- Review does not converge after five loops: stop and escalate.
- Pre-existing bug outside the change: defer to the board; do not fix it here.
- Task too large to split: carve out the first independently runnable slice and
  say why.
- User insists on everything at once: state the trade-off once, respect the
  choice.

## Done and evidence

Done for this stage means the Spec criteria are verified and the board row is
`review` / the plan is `built`; the work item is not `done`.

Evidence to show:

- The red output for each behavior that needed a new test.
- The green run, with counts.
- The criterion-to-evidence table.
- The review findings and their resolution; deferred items.
- In parent-branch mode, the child's files/evidence and the parent verification
  result.
- The final `.osp/kanban.md` row state (`review`) and the plan state (`built`).

## Boundaries

- No `done`, no push, no remote operations unless the user asks; acceptance is a
  separate gate.
- No child branch or per-child merge when `parent: K<n>` is present.
- No behavior change in refactor mode; re-triage to `osp-feature`.
- No speculative refactors, abstractions, or files outside the Spec's scope.
- No new dependency without approval (`OSP_DEPS_NEED_APPROVAL`).
- No advanced constructs when plain code does the job.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.

## Merged references (K103)

| Mode | Reference | Absorbed from |
|---|---|---|
| implement-spec | `references/osp-implement-spec.md` | `osp-implement-spec` |
