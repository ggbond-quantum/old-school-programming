---
name: osp-build
description: 'Turn a Spec into working, verified code in small runnable steps, with a failing test first, then review and write-back. Use when the user delegates a feature, bug fix, or meaningful change and a Spec exists or should be created.'
---

# OSP Build

## Purpose

Turn a Spec into a hardened, reviewable result. The Spec is the sole source of truth
for scope and acceptance; `skills/old-school-programming/SKILL.md` governs every code
step. Nothing here overrides the old-school rules.

## When to use / when not

Use when the user delegates a feature, a feature-sized slice, a bug fix, or a behavior
change, including a bare issue link.

Do not use for obvious, low-risk mechanical work: ignore-file edits, typo-only,
formatting-only, or configuration hygiene. Do not take over the user's own interactive
edits or version-control operations that only record existing work.

## Inputs

- The active Spec: `docs/specs/<yyyy-mm-dd>-<slug>.md`.
- `docs/trd/<...>/conventions.md` — binding for naming, formatting, and prohibitions.
- `docs/trd/<...>/architecture.md` and the ADRs it cites — binding invariants.
- `docs/prd/<...>/features.md` when the Spec traces to a PRD.
- `.osp/plan.md` and the board row in `.osp/kanban.md`.

## Ready for development standard

A Spec is ready when every criterion is:

- **Actionable** — a concrete file, behavior, or command.
- **Logical** — ordered by dependency.
- **Testable** — checkable `- [ ]` with observable evidence.
- **Complete** — no placeholders or `TBD`.
- **Sufficient** — no unresolved requirement, dependency, or implementation gap.
- **Coherent** — no internal contradiction or unresolved ambiguity.

If it is not ready, stop and run `skills/osp-sprint-planning/SKILL.md`; do not guess
missing criteria.

## Procedure

### 1. Route to the Spec

Work through these in order; stop at the first that identifies the target:

1. An explicit Spec path in the request.
2. A clear reference in recent conversation.
3. An active `doing` row on the board (`python scripts/osp_board.py list`); confirm it
   is the intended task.
4. Active Specs with `Status: draft` or `active`; list them and ask which to resume or
   whether to start new work.

If no Spec exists, scaffold one with `/osp-doc spec` and fill its criteria before
writing code. Freeform intent is not permission to skip the Spec.

### 2. Check scope and baseline

Run the single-goal test: would two parts ship, be reviewed, and be merged
independently? If yes, present the split and let the user choose split or keep all.
Never split cross-layer details of one user goal.

Record the starting point exactly: `git rev-parse HEAD`. Report the full hash and keep
it verbatim. Do not run version-control operations beyond reading state.

### 3. Plan the steps

- Read the conventions and architecture before opening an editor.
- Investigate the code and write down the files, symbols, what to reuse, and what must
  not change. Do not ask the user what the repository can answer.
- Break the work into steps that each add one runnable capability and map to one or
  more criteria.
- Write the step list and the mirrored criteria into `.osp/plan.md`.
- Ensure the board row exists and is `doing`:
  `python scripts/osp_board.py add "<task>" --spec docs/specs/<file>.md` when missing,
  then `python scripts/osp_board.py move <id> doing`.
- Present the plan and wait for approval. No intermediate approvals after that.

### 4. Implement, one step at a time

For each step deliver only that step, with the three essentials:

1. **What this step does** — one sentence.
2. **What the new code does** — block by block, in plain language; one sentence for
   every new term.
3. **What a successful run should show** — the observable result.

Rules for the loop:

- Red first: write or run the failing test that proves the missing behavior. Show the
  failure.
- Green: make the smallest change that passes. No extra features, no drive-by cleanup.
- One error at a time: when the run fails, fix that error before adding anything.
- Never refactor while red, and never rewrite working code or rename used variables
  without cause.
- Basic readable syntax first; understandability beats brevity.
- Stop before the next step and let the user confirm the run.

Keep a criterion open until you can show the evidence that closes it.

### 5. Verify against the Spec

- Run the full suite: `uv run pytest` and `node --test` (or the project's documented
  commands, unchanged).
- Build a criterion-to-evidence table: each criterion, the command or observation, and
  the result.
- Audit behavior coverage: every branch, input case, or edge case the Spec lists must
  be covered by a test that ran and passed. A test that exists but was skipped,
  filtered, or did not run counts as missing.
- If a test and the Spec disagree, never edit the expectation to match the code. Fix
  the code, or stop and ask the user when the Spec itself is ambiguous.
- Do not claim done on the strength of "it should work".

### 6. Review

Run `skills/osp-code-review/SKILL.md` against the change, with the Spec as the claims
input. Apply triage outcomes:

- Decision-needed findings: the user decides.
- Patch findings: apply the smallest correct fix.
- Defer findings: they leave this task, recorded on the board.
- At most five review loops; beyond that, stop and escalate to the user.

After patches, re-run the affected tests and rebuild the criterion-to-evidence table.

### 7. Close out

1. Check off every criterion in the Spec and in `.osp/plan.md`.
2. Execute the Spec's Write-back check: new decision → ADR; conventions or
   architecture changed → TRD; structure changed → `python scripts/osp_init.py`.
3. Move the board row:
   `python scripts/osp_board.py move <id> done`. If it REFUSES, finish the listed
   criteria — never hand-edit the board.
4. Report one short summary: what changed, the verification result, review outcome,
   and any deferred items. Offer a commit; do not create one or push unless asked.

## Hook blocks

`OSP_OUT_OF_SCOPE`, `OSP_DEPS_NEED_APPROVAL`, `OSP_UNREQUESTED_HASH`, and
`OSP_EVIDENCE_GATE` are not errors. Relay the reason code and the resolution path
(`/osp-why`), and widen scope only through the user's decision (`/osp-arm`). Never
bypass a block silently.

## Failure strategies

- Missing or thin Spec: say what is missing and route to readiness; do not invent.
- Test cannot go green after a genuine attempt: report the failing output and the
  cause, not a workaround.
- Task too large to split: carve out the first independently runnable slice and say
  why.
- User insists on everything at once: state the trade-off once, respect the choice.

## Done and evidence

Done means the Spec criteria are all checked and the row is `done`.

Evidence to show:

- The red output for each behavior that needed a new test.
- The green run for `uv run pytest` and `node --test`, with counts.
- The criterion-to-evidence table.
- The review findings and their resolution.
- The final `python scripts/osp_board.py list` output.

## Boundaries

- No commits, pushes, or remote operations unless the user asks.
- No speculative refactors, abstractions, or files outside the Spec's scope.
- No new dependency without approval (`OSP_DEPS_NEED_APPROVAL`).
- No advanced constructs when plain code does the job.
