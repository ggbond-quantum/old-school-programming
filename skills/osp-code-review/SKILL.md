---
name: osp-code-review
description: '[Testing & quality] Review code changes with independent review layers, verify every finding against the real code, triage it, and write the outcome back to the Spec; also receive review findings and respond with technical rigor (verify each finding, fix one item at a time, push back with evidence). Use when the user says run code review, review this code, or a review verdict lands on your change. Not for codebase-wide architecture review or security audits.'
---

# OSP Code Review

## Purpose

Review code changes adversarially: no noise, no filler. Every finding is verified at
its cited file and line before it is reported, and every accepted finding is fixed or
recorded. Findings are written to the Spec so the review survives the session.

## When to use / when not

Use after implementation, before declaring a Spec satisfied. For a
behavior-preserving refactor, use the `refactor` depth and the Refactor lens.
Not for generating tests (`skills/osp-tdd/references/osp-qa-generate-e2e-tests.md`) or
implementing a fix.

## Review layers

| Layer | Purpose | Runs when |
|---|---|---|
| Blind hunter | Context-free read of the diff; finds what is missing, not only what is wrong | always |
| Edge-case hunter | Traces changed paths, removed behavior, and falsifies the change's claims | always |
| Verification gap | Checks whether claimed verification exists and asserts the behavior | always |
| Acceptance auditor | Checks the diff against the Spec's criteria and constraints | with a Spec |
| Standards | Checks the repo's documented rules plus the Fowler smell baseline; the repo standard overrides the baseline; smells are judgement calls | thorough |
| Structure | Checks module dependencies, cycles, layer violations, public interfaces, and data flow (source -> transform -> store/output), ownership, validation, error paths, and side effects | thorough |
| Refactor | Checks behavior preservation, structure-goal attainment, scope discipline, and rollback; a behavior change is a Blocker | refactor work or a refactor-mode review |

## Depth and timing

| Depth | Lenses | When |
|---|---|---|
| `quick` | Blind + Acceptance (+ Spec) | After a green slice; optional and non-blocking |
| `thorough` | All six (+ Refactor for refactor work) | After implementation and tests are green, before merge; mandatory for cross-module, public-interface, security, data-loss, or T-large work |
| `refactor` | Blind, Edge, Verification, Acceptance, Refactor, Structure | A behavior-preserving refactor; baseline green before and after |

- ADR/TRD review runs before the architecture decision.
- The gate review happens after tests are green; never review a red tree as the
  merge gate.
- T-large child and integrated review details are owned by the architecture lane
  routes; a refactor uses the `refactor` depth and the Refactor lens.

## Step 1: Gather context

Find the target in this order; stop at the first hit.

1. **Explicit reference** — a Spec path, commit, branch, pull request, or pasted diff.
   Diff-mode words narrow the source: "staged" → staged only; "uncommitted" or
   "working tree" → `git diff HEAD`; "vs main" → branch diff; a range → that range.
2. **Recent conversation** — a Spec path, commit, branch, or change description.
3. **Board** — read `.osp/kanban.md`. One `doing` row: offer it. Several:
   list them and ask.
4. **Version control state** — if the tree is dirty or HEAD is not the default branch,
   state the branch and full hash and ask whether to review those changes.
5. **Ask** — uncommitted, staged only, branch diff (ask the base), commit range, or a
   provided diff or file list.

Resolve the Spec: no-Spec mode when the request says so; otherwise use a known Spec
path, or ask for one versus continuing without one.

## Step 2: Stage the inputs

Write the chosen diff to a uniquely named file in the system temp directory; hand the
layers that path, never the diff text.

- Staged only: `git diff --cached > <diff-file>`
- Uncommitted: `git diff HEAD > <diff-file>`
- Branch diff: `git diff <base>...HEAD > <diff-file>` (verify the base exists)
- Range: `git diff <range> > <diff-file>` (verify the range resolves)
- File list: `git diff HEAD -- <paths> > <diff-file>`; add untracked files with
  `git diff --no-index /dev/null <path> >> <diff-file>`

If the diff is empty, stop. Above roughly 3000 lines, warn and offer one file group at a
time. Set the claims input to the Spec path: the change's own account of itself —
testimony, not evidence — for the edge-case layer only. Present a checkpoint of files
changed, lines added and removed, Spec mode, and loaded context; halt.

## Step 3: Run the layers

Announce skipped layers first ("Acceptance auditor skipped — no Spec provided"). If
parallel subagents are available, launch every active layer before reading any result
and wait for all. If not, run the layers sequentially and label each layer's findings.

- **Blind hunter** — read the diff as a context-free reviewer. Compute a finding floor
  `N = min(floor(sqrt(kB) + 1), 10)` from the diff size in kilobytes, state the
  arithmetic, and report at least `N` issues to fix or improve. Findings only.
- **Edge-case hunter** — trace each changed path, then run a deletion check (did removed
  code carry behavior or a contract not re-established?) and a claims check (read only
  the Spec's background and criteria; falsify each claim against the traced code).
- **Verification gap** — for each verification claim, find the test or command, confirm
  it exists, actually runs, and asserts the claimed behavior. Cite the searches run.
  Findings arrive pre-verified.
- **Acceptance auditor** — compare the diff to each Spec criterion and constraint;
  report violations, deviations from intent, and missing specified behavior, quoting the
  criterion.
- **Refactor** — for a refactor work item, check that the behavior baseline is green
  before and after, public-behavior assertions did not change, the structure goal is met
  (deletion test, coupling/locality), the diff contains no behavior change or drive-by
  fix, and the batch is rollback-able. A behavior change is a Blocker.

If a layer fails or returns nothing, record its name as failed and continue. A review
with failed layers is not a clean review.

## Step 4: Triage

Normalize every finding: `id`, `source` layer, `title`, `detail`, `location`. Disregard
any severity a layer assigned. Render exactly one verdict per finding after checking the
cited location and enough surrounding code to answer yes or no.

- `blocker` — correctness, security, data loss, public-interface break, missing
  verification, or a one-way-door violation. The bad outcome is real and blocks
  merge and acceptance.
- `high` — a module boundary/coupling violation, data-flow error, missing
  required Spec behavior, or a critical test gap. The bad outcome is real and
  blocks acceptance.
- `medium` — maintainability, an edge case, a performance risk, or a convention
  violation. Fix or defer with an owner.
- `low` — naming, style, minor duplication, or an optional improvement. Record
  or defer.
- `false` — the bad outcome does not happen at the cited location. Write what disproves
  this specific claim.
- `maybe-false` — the code leaves it genuinely open. Write what would settle it.

Verification-gap findings skip verification; trust them as filed.

Reject `false` findings on their refutation. Reject `low` findings when everyday users or developers are unlikely to meet the defect and the fix is more than a direct correction or deletion. Reject any finding whose fix is to edit the Spec under review.

Group survivors only by shared root cause — never by shared location or shared fix. An
entry carries all members' bad outcomes and the highest verdict; its source joins the
contributing layers with `+`. Route each entry into exactly one bucket:

- **decision_needed** — the fix cannot be chosen without the user's intent; only when a
  Spec is in use. Without one, reclassify as `patch` when the fix is unambiguous,
  otherwise `defer`.
- **patch** — the fix is unambiguous, adds no public surface, and guards no state you
  did not demonstrate.
- **defer** — pre-existing, not caused by this change; or an unverified `maybe-false`
  claim that would be medium or high if true; or a fix that edits agent-context files
  such as rules.

## Step 5: Present and record

If a Spec is in use, append `## Review findings` before offering actions:

```markdown
- [ ] [Review][Decision] <title> — <detail>
- [ ] [Review][Patch] <title> [<file>:<line>]
- [x] [Review][Defer] <title> [<file>:<line>] — deferred: <reason>
```

End with a `Rejected` appendix: one line per rejected finding — `false` with its
refutation, `low` with why it is not worth fixing. Never silently drop a finding.

Announce counts by severity (blocker/high/medium/low) and by bucket (decision-needed, patch, deferred, rejected). If a layer failed, say so
before the counts; with zero findings and a failed layer, warn that the review may be
incomplete rather than announcing a clean review. If nothing survives, say "Clean
review — all layers passed" and go to Step 7.

## Step 6: Act

Resolve `decision_needed` first, one at a time or as related batches: present the options
and consequences, then halt for the user's numbered choice. A resolved item becomes
`patch`, `defer`, or rejected.

Then offer, and halt for a numbered choice:

1. **Apply every patch** — fix all now, no per-item confirmation; do not touch deferred
   or unresolved decision items.
2. **Leave as action items** — with a Spec they are already written; also add one board
   row per item:
   append a backlog row `review: <title> [<file>:<line>]` with the Spec path.
3. **Walk through each patch** — show detail, diff context, and the proposed fix, then
   re-offer the choice.

After applying patches, re-run the affected tests and show the output. Report what was
fixed, deferred, and rejected.

## Step 7: Write back and close

Read the reviewer package (`roles/reviewer/role.toml` + `SKILL.md`), then:

1. Check that every Spec criterion has observable evidence; a patch alone never satisfies one.
2. Run the Spec's Write-back check: new decision → ADR; conventions or architecture
   changed → TRD; structure changed → `/osp-init`.
3. If all decision and patch findings are resolved and no `blocker` or `high` finding is
   open, and every `medium` is fixed or deferred with an owner, set the Spec
   `Status: satisfied` and set the board row to `done` only when every criterion is
   checked; otherwise list the remaining criteria.
4. Otherwise leave the Spec `active` and the row `doing`, and list what remains.

End with a short summary: status, issues fixed, action items created, deferred,
rejected. Offer: address remaining findings and re-review, return to build, or finish.

## Done and evidence

Done means every finding has a verdict and a resolution, and the Spec and board reflect
the real state. Show the diff statistics, each layer's status (including failures), the
verdict lines, the patch test output, the `## Review findings` path, and the final board
output.

## Response

The producing role follows `osp-receive-review`: read, restate, verify at
`file:line`, evaluate, respond technically, then fix one item at a time with
tests. The reviewer does not edit code; findings go back to the producer, who
fixes them and asks for a re-check.

## Boundaries

- Read-only until the user approves a patch; no `git add`, commit, or push.
- Do not fix findings by editing the Spec's criteria.
- Do not invent a severity scale, rank by a layer's severity, or bypass the done gate.

## Merged references (K103)

| Mode | Reference | Absorbed from |
|---|---|---|
| receive-review | `references/osp-receive-review.md` | `osp-receive-review` |
