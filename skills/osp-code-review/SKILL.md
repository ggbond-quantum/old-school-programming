---
name: osp-code-review
description: '[Testing & quality] Review code with independent lenses and verify findings before they reach the producer. Not for architecture review or security audits.'
---

# OSP Code Review

Adversarial review: verify every finding at its cited file and line; every accepted finding is fixed or recorded.

## Trigger

- After implementation, before declaring a Spec satisfied; after a green slice (`quick`, optional), before merge (`thorough`), or for a behavior-preserving refactor (`refactor`).
- A producer asks for an independent review of a diff, branch, commit range, or Spec implementation.
- Not for architecture review or security audits, generating tests (`../osp-build/references/qa-generate-e2e-tests.md`), or implementing a fix.

## Procedure

Findings go into the Spec when one is in use, so the review survives the session; otherwise back to the requester.

| Layer | Purpose | Runs when |
|---|---|---|
| Blind hunter | Context-free diff read; finds what is missing, not only what is wrong | every depth |
| Edge-case hunter | Traces changed paths and removed behavior; falsifies the change's claims | thorough, refactor |
| Verification gap | Claimed verification exists, runs, and asserts the behavior | thorough, refactor |
| Acceptance auditor | Diff versus the Spec's criteria and constraints | quick with a Spec; thorough, refactor |
| Standards | Repo rules plus the Fowler smell baseline; repo overrides baseline; smells are judgement calls | thorough |
| Structure | Dependencies, cycles, layer violations, public interfaces, data flow, ownership, validation, error paths, side effects | thorough |
| Refactor | Behavior preservation, structure goal, scope discipline, rollback; a behavior change is a Blocker | refactor work |

| Depth | Lenses | When |
|---|---|---|
| `quick` | Blind + Acceptance (+ Spec) | After a green slice; optional, non-blocking |
| `thorough` | All six (+ Refactor for refactor work) | Tests green, before merge; mandatory for cross-module, public-interface, security, data-loss, or large/high-risk work (T-large) |
| `refactor` | Blind, Edge, Verification, Acceptance, Refactor, Structure | Behavior-preserving refactor; baseline green before and after |

Gate review runs after tests are green, never on a red tree; ADR/TRD review runs before the architecture decision; T-large structural batches use the `refactor` depth and Refactor lens.

### Step 1: Gather context

Find the target, first hit wins: (1) explicit reference — Spec path, commit, branch, PR, or pasted diff; diff-mode words narrow it ("staged" → staged only; "uncommitted"/"working tree" → `git diff HEAD`; "vs main" → branch diff; a range → that range); (2) recent conversation; (3) `.osp/kanban.md` when present — offer the `doing` row, list several and ask; (4) dirty tree or non-default HEAD — state branch and full hash, ask whether to review; (5) ask. Resolve the Spec: no-Spec mode on request; otherwise a known path, or ask.

### Step 2: Stage the inputs

Write the diff to a uniquely named temp file; hand the layers that path, never the diff text.

- Staged: `git diff --cached > <diff-file>`; uncommitted: `git diff HEAD > <diff-file>`
- Branch: `git diff <base>...HEAD > <diff-file>`; range: `git diff <range> > <diff-file>` (verify base/range resolves)
- File list: `git diff HEAD -- <paths>`; untracked: `git diff --no-index /dev/null <path> >> <diff-file>`

Empty diff: stop. Above ~3000 lines, offer one file group at a time. The Spec path is the claims input — testimony, not evidence — for the edge-case layer only. Checkpoint: files changed, lines added/removed, Spec mode, loaded context; halt.

### Step 3: Run the layers

Announce skipped layers first. Launch all active layers as parallel subagents when available, else run sequentially and label findings.

- **Blind hunter**: context-free read; findings defensible at `file:line`; zero findings is legitimate — name the areas inspected; never invent issues to meet a count.
- **Edge-case hunter**: trace each changed path; deletion check (removed behavior or contract not re-established?); claims check against the Spec's background and criteria only.
- **Verification gap**: each verification claim — find the test or command, confirm it exists, runs, and asserts the claim; cite the searches; findings arrive pre-verified.
- **Acceptance auditor**: quote each violated criterion, deviation from intent, or missing specified behavior.
- **Refactor**: baseline green before and after; public-behavior assertions unchanged; structure goal met (deletion test, coupling/locality); no behavior change or drive-by fix; rollback-able batch.

A layer that fails or returns nothing is recorded as failed; a review with failed layers is not clean.

### Step 4: Triage

Normalize findings (`id`, `source`, `title`, `detail`, `location`); ignore layer-assigned severity. One verdict per finding after checking the cited location and enough surrounding code.

- Severity ladder (`blocker`, `high`, `medium`, `low`) and gate meanings: `../osp-workflow/review.md` ("Severity and response").
- `false` — the bad outcome does not happen there; write the refutation. `maybe-false` — genuinely open; write what would settle it. Verification-gap findings are trusted as filed.

Reject `false` on its refutation; reject `low` when users are unlikely to meet the defect and the fix exceeds a simple correction; reject fixes that edit the Spec under review. Group survivors by shared root cause only — never location or fix; an entry carries all bad outcomes, the highest verdict, and sources joined with `+`. One bucket each:

- **decision_needed** — needs the user's intent; only with a Spec, else `patch` when unambiguous, otherwise `defer`.
- **patch** — unambiguous fix, no new public surface, no guarding undemonstrated state.
- **defer** — pre-existing; or unverified `maybe-false` that would be medium/high; or a fix editing agent-context files such as rules.

### Step 5: Present and record

With a Spec, append `## Review findings` before offering actions:

```markdown
- [ ] [Review][Decision] <title> — <detail>
- [ ] [Review][Patch] <title> [<file>:<line>]
- [x] [Review][Defer] <title> [<file>:<line>] — deferred: <reason>
```

Add a `Rejected` appendix — one line per rejection with its reason
(no silent drop: `../osp-workflow/review.md`). Announce counts by severity and bucket; failed layers before the counts. Zero findings with a failed layer → warn the review may be incomplete; nothing surviving and no failure → "Clean review — all layers passed", go to Step 7.

### Step 6: Act

Resolve `decision_needed` first: options and consequences, halt for the user's numbered choice; resolved items become `patch`, `defer`, or rejected. Then offer, halting for a numbered choice: (1) **Apply every patch** — the choice is explicit approval to apply all patches now, no per-item confirmation; deferred and unresolved items untouched; (2) **Leave as action items** — already in the Spec; with an OSP board add one backlog row per item, `review: <title> [<file>:<line>]` plus the Spec path; (3) **Walk through each patch** — detail, diff context, proposed fix, then re-offer. After patches, re-run affected tests and show output; report fixed, deferred, rejected.

### Step 7: Write back and close

Read the reviewer persona (`roles/reviewer/SOUL.md`) when shipped. With a Spec: every criterion needs observable evidence — a patch alone never satisfies one; run the Write-back check (decision → ADR; conventions/architecture → TRD; structure → `/osp-init`). Set `Status: satisfied` and row `done` only when every criterion is checked, decision/patch findings resolved, no `blocker`/`high` open, and every `medium` fixed or deferred with an owner; otherwise leave `active`/`doing` and list what remains. Without a Spec or row, report status and findings; invent nothing. End with a summary and offer: fix and re-review, return to build, or finish.

### Done and evidence

Every finding has a verdict and resolution; Spec and board reflect reality. Show diff statistics, layer statuses including failures, verdict lines, patch test output, the `## Review findings` path, board output when a row exists.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Depth gate: per the depth table; `refactor` needs the baseline green before and after.
- Severity ladder and gate meanings: `../osp-workflow/review.md`.
- Close gate: Spec `Status: satisfied` and row `done` only with observable evidence per criterion and no open `blocker`/`high`.

## Stop

- Read-only until the user approves a patch; no `git add`, commit, or push. The producer follows `osp-receive-review`.
- Never fix findings by editing the Spec's criteria; never invent a severity scale or rank by a layer's severity.
- Not for generating tests or implementing fixes; hand them to the producer.
- Never self-accept.