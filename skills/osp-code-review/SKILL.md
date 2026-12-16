---
name: osp-code-review
description: '[Testing & quality] Review code with independent lenses and verify findings before they reach the producer. Not for architecture review or security audits.'
---

# OSP Code Review

Review code changes adversarially, verify every finding at its cited file and line, and route accepted findings to a fix or a record.

## Trigger

- After implementation, before declaring a Spec satisfied when a Spec is in use; after a green slice (`quick`, optional), before merge (`thorough`), or for a behavior-preserving refactor (`refactor`).
- A producer asks for an independent review of a diff, branch, commit range, or Spec implementation.
- Not for architecture review or security audits, generating tests (`../osp-build/references/qa-generate-e2e-tests.md`), or implementing a fix.

## Procedure

No noise, no filler: every finding is verified at its cited file and line before it is reported, and every accepted finding is fixed or recorded. Findings are written to the Spec when one is in use, so the review survives the session; otherwise they are returned to the requester.

| Layer | Purpose | Runs when |
|---|---|---|
| Blind hunter | Context-free read of the diff; finds what is missing, not only what is wrong | every depth |
| Edge-case hunter | Traces changed paths, removed behavior, and falsifies the change's claims | thorough and refactor |
| Verification gap | Checks whether claimed verification exists and asserts the behavior | thorough and refactor |
| Acceptance auditor | Checks the diff against the Spec's criteria and constraints | quick with a Spec; thorough and refactor |
| Standards | Checks the repo's documented rules plus the Fowler smell baseline; the repo standard overrides the baseline; smells are judgement calls | thorough |
| Structure | Checks module dependencies, cycles, layer violations, public interfaces, and data flow (source -> transform -> store/output), ownership, validation, error paths, and side effects | thorough |
| Refactor | Checks behavior preservation, structure-goal attainment, scope discipline, and rollback; a behavior change is a Blocker | refactor work or a refactor-mode review |

| Depth | Lenses | When |
|---|---|---|
| `quick` | Blind + Acceptance (+ Spec) | After a green slice; optional and non-blocking |
| `thorough` | All six (+ Refactor for refactor work) | After implementation and tests are green, before merge; mandatory for cross-module, public-interface, security, data-loss, or large/high-risk work (T-large when OSP sizing is used) |
| `refactor` | Blind, Edge, Verification, Acceptance, Refactor, Structure | A behavior-preserving refactor; baseline green before and after |

- ADR/TRD review runs before the architecture decision; the gate review happens after tests are green, never on a red tree as the merge gate.
- T-large structural-batch and behavior/fix review details belong to the refactor lane routes; structural batches use the `refactor` depth and the Refactor lens.

### Step 1: Gather context

Find the target in this order; stop at the first hit: (1) explicit reference — Spec path, commit, branch, pull request, or pasted diff, with diff-mode words narrowing the source ("staged" → staged only; "uncommitted" or "working tree" → `git diff HEAD`; "vs main" → branch diff; a range → that range); (2) recent conversation — a Spec path, commit, branch, or change description; (3) board when present — read `.osp/kanban.md` if it exists, offer the one `doing` row, list several and ask; (4) version control state — if the tree is dirty or HEAD is not the default branch, state the branch and full hash and ask whether to review those changes; (5) ask — uncommitted, staged only, branch diff (ask the base), commit range, or a provided diff or file list. Resolve the Spec: no-Spec mode when the request says so; otherwise use a known Spec path, or ask for one versus continuing without one.
### Step 2: Stage the inputs

Write the chosen diff to a uniquely named file in the system temp directory; hand the layers that path, never the diff text.

- Staged only: `git diff --cached > <diff-file>`
- Uncommitted: `git diff HEAD > <diff-file>`
- Branch diff: `git diff <base>...HEAD > <diff-file>` (verify the base exists)
- Range: `git diff <range> > <diff-file>` (verify the range resolves)
- File list: `git diff HEAD -- <paths> > <diff-file>`; add untracked files with `git diff --no-index /dev/null <path> >> <diff-file>`

If the diff is empty, stop. Above roughly 3000 lines, warn and offer one file group at a time. When a Spec is in use, set the claims input to its path — the change's own account of itself, testimony rather than evidence — for the edge-case layer only. Present a checkpoint of files changed, lines added and removed, Spec mode, and loaded context; halt.
### Step 3: Run the layers

Announce skipped layers first ("Acceptance auditor skipped — no Spec provided"). If parallel subagents are available, launch every active layer before reading any result and wait for all; otherwise run the layers sequentially and label each layer's findings.

- **Blind hunter**: read the diff as a context-free reviewer; report only findings defensible at `file:line`; a clean diff may produce zero findings; do not invent issues to meet a count; if you find nothing, name the areas inspected so the zero reads as evidence, not a skipped layer.
- **Edge-case hunter**: trace each changed path, then run a deletion check (did removed code carry behavior or a contract not re-established?) and, when a Spec is in use, a claims check (read only its background and criteria; falsify each claim against the traced code).
- **Verification gap**: for each verification claim, find the test or command and confirm it exists, actually runs, and asserts the claimed behavior; cite the searches run; findings arrive pre-verified.
- **Acceptance auditor**: compare the diff to each Spec criterion and constraint; report violations, deviations from intent, and missing specified behavior, quoting the criterion.
- **Refactor**: check the behavior baseline is green before and after, public-behavior assertions did not change, the structure goal is met (deletion test, coupling/locality), the diff contains no behavior change or drive-by fix, and the batch is rollback-able; a behavior change is a Blocker.

If a layer fails or returns nothing, record its name as failed and continue. A review with failed layers is not a clean review.
### Step 4: Triage

Normalize every finding (`id`, `source` layer, `title`, `detail`, `location`); disregard any severity a layer assigned. Render exactly one verdict per finding after checking the cited location and enough surrounding code to answer yes or no.

- The severity ladder (`blocker`, `high`, `medium`, `low`) and its gate meanings are owned by `../osp-workflow/review.md` ("Severity and response").
- `false` — the bad outcome does not happen at the cited location; write what disproves this specific claim. `maybe-false` — the code leaves it genuinely open; write what would settle it. Verification-gap findings skip verification; trust them as filed.

Reject `false` findings on their refutation. Reject `low` findings when everyday users or developers are unlikely to meet the defect and the fix is more than a simple correction or deletion. Reject any finding whose fix is to edit the Spec under review. Group survivors only by shared root cause — never by shared location or shared fix. An entry carries all members' bad outcomes and the highest verdict; its source joins the contributing layers with `+`. Route each entry into exactly one bucket:

- **decision_needed** — the fix cannot be chosen without the user's intent; only when a Spec is in use; without one, reclassify as `patch` when the fix is unambiguous, otherwise `defer`.
- **patch** — the fix is unambiguous, adds no public surface, and guards no state you did not demonstrate.
- **defer** — pre-existing, not caused by this change; or an unverified `maybe-false` claim that would be medium or high if true; or a fix that edits agent-context files such as rules.

### Step 5: Present and record

If a Spec is in use, append `## Review findings` before offering actions:

```markdown
- [ ] [Review][Decision] <title> — <detail>
- [ ] [Review][Patch] <title> [<file>:<line>]
- [x] [Review][Defer] <title> [<file>:<line>] — deferred: <reason>
```

End with a `Rejected` appendix: one line per rejected finding — `false` with its refutation, `low` with why it is not worth fixing. Never silently drop a finding. Announce counts by severity (blocker/high/medium/low) and by bucket (decision-needed, patch, deferred, rejected). If a layer failed, say so before the counts; with zero findings and a failed layer, warn that the review may be incomplete rather than announcing a clean review. If nothing survives and no layer failed, say "Clean review — all layers passed" and go to Step 7.

### Step 6: Act

Resolve `decision_needed` first, one at a time or as related batches: present the options and consequences, then halt for the user's numbered choice; a resolved item becomes `patch`, `defer`, or rejected. Then offer, and halt for a numbered choice: (1) **Apply every patch** — the user's choice is the explicit approval for the reviewer to apply all patches now, with no per-item confirmation; do not touch deferred or unresolved decision items; (2) **Leave as action items** — with a Spec they are already written; when the project has an OSP board, also add one backlog row per item, `review: <title> [<file>:<line>]` with the Spec path; without a board, keep the list in the response; (3) **Walk through each patch** — show detail, diff context, and the proposed fix, then re-offer the choice. After applying patches, re-run the affected tests and show the output. Report what was fixed, deferred, and rejected.

### Step 7: Write back and close

Read the reviewer role package from the OSP bundle (`roles/reviewer/SOUL.md` + `SKILL.md`) when the bundle ships one; a host project does not need a project-level `roles/` directory. Then: (1) with a Spec in use, check every criterion has observable evidence — a patch alone never satisfies one; (2) with a Spec in use, run its Write-back check: new decision → ADR; conventions or architecture changed → TRD; structure changed → `/osp-init`; (3) with a Spec and a board row, set the Spec `Status: satisfied` and the row `done` only when every criterion is checked, all decision and patch findings are resolved, no `blocker` or `high` is open, and every `medium` is fixed or deferred with an owner; otherwise leave the Spec `active` and the row `doing`, and list what remains; (4) without a Spec or board row, report the review status and remaining findings; do not invent a Spec, a board, or a status field. End with a short summary: status, issues fixed, action items created, deferred, rejected. Offer: address remaining findings and re-review, return to build, or finish.

### Done and evidence

Every finding has a verdict and a resolution; when a Spec or board row exists, it reflects the real state. Show the diff statistics, each layer's status (including failures), the verdict lines, the patch test output, the `## Review findings` path when written, and the board output when a row exists.

### Response and boundaries

The producing role follows `osp-receive-review`. The reviewer stays read-only until the user approves a patch (Step 6); without that approval, findings go back to the producer, who fixes them and asks for a re-check. Read-only until the user approves a patch; no `git add`, commit, or push. Do not fix findings by editing the Spec's criteria. Do not invent a severity scale, rank by a layer's severity, or bypass the done gate.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Depth gate: `quick` is optional after a green slice; `thorough` is mandatory before merge for cross-module, public-interface, security, data-loss, or large/high-risk work (T-large when OSP sizing is used); `refactor` requires the baseline green before and after.
- Gate review runs after tests are green, never on a red tree; ADR/TRD review runs before the architecture decision; T-large structural batches use the `refactor` depth and Refactor lens.
- Severity ladder (`blocker`, `high`, `medium`, `low`) and gate meanings: `../osp-workflow/review.md`.
- Evidence: diff statistics, every layer's status including failures, verdict lines, patch test output, `## Review findings` path when written, board output when a row exists.
- Close gate: Spec `Status: satisfied` and row `done` only when every criterion has observable evidence and no `blocker`/`high` is open.

## Stop

- Read-only until the user approves a patch; no `git add`, commit, or push.
- Do not fix findings by editing the Spec's criteria.
- Do not invent a severity scale, rank by a layer's severity, or bypass the done gate.
- Not for generating tests or implementing a fix; hand fixes to the producer.
- Never self-accept.
