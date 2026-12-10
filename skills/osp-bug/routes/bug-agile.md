# Bug Agile Lane — T-small and T-medium

This route is loaded by `osp-bug` after triage. It defines the stages, the
stage owner, the artifact, the gate, and the human touch. Shared gates live in
`../../osp-workflow/protocol.md`; the Bug size rubric lives in
`../../osp-triage/triage.md`.

## T-small

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | `K<n>`, severity, size T-small, `.osp/plan.md` metadata | intake | P0 notification |
| 2 | RED reproduce | engineer (`osp-tdd`; pm worker-lead framing) | Failing test or deterministic script with captured output | RED | No |
| 3 | fix | engineer | Code; one-line root cause in `plan.md` | review baseline | No |
| 4 | GREEN | engineer (`osp-tdd`) | Regression test plus full suite | review baseline | No |
| 5 | evidence review | reviewer | Worklog verdict; reviews the worktree before commit | review | No |
| 6 | commit + framing confirmation + merge + accept | pm commit batch; router + client merge | Post-review batch; one combined ticket | commit + merge+accept | Yes, once |
| 7 | writeback + close | worker lead / reviewer; router closes | Criteria checked, worklog, board `done` | done | No |

Rules:

- Internal framing happens before RED: observed behavior, expected behavior,
  expectation source, affected modules, acceptance, severity. The client
  confirmation is batched into the single checkpoint.
- `osp-problem-definition` is used only when the expectation is contested or the
  scope is ambiguous; otherwise at most one clarification round (≤4 questions).
- RED is `osp-tdd`: a failing test where a test surface exists, otherwise a
  deterministic reproduction script. An intermittent failure stops this lane and
  creates a diagnostic Experiment child (`parent=K<bug>`), capped at T-medium; a
  T-large diagnosis re-grades the Bug to its architecture lane.
- The fix is the smallest change that removes the root cause; no drive-by
  refactors, no adjacent defects in the same commit.
- Each Bug uses its own `fix/K<n>-<slug>` branch; a T-small batch shares only the
  checkpoint, never the commits or the regression tests.
- Review is an evidence check, not a deep code review. The worker lead never
  signs it; the PM commits the batch only after the reviewer's verdict.
- Up to three T-small Bugs in the same subsystem may share one merge+accept
  checkpoint; each Bug keeps its own commits and regression test.
- Batch merge order is dependency order, then regression risk (highest first),
  then item id. Merge one branch at a time; after each merge, refresh the next
  branch onto the updated integration head and re-run its regression and the
  suite. A refresh conflict or a shared file/test surface splits the batch: the
  later Bug waits for the next checkpoint. The batch ticket lists the order and
  the `base:<sha>` for each branch.

## T-medium

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | `K<n>`, severity, size T-medium | intake | No |
| 2 | framing + Spec | pm (worker lead) + client | `docs/specs/<date>-<slug>.md` from `templates/spec/bug-spec.md`; six framing items; at most one clarification round; requirement commit | framing + readiness | Yes, once |
| 3 | RED reproduce | engineer (`osp-tdd`) | Failing test or deterministic script with output | review baseline | No |
| 4 | fix | engineer | Code; root cause written before GREEN | review baseline | No |
| 5 | GREEN | engineer (`osp-tdd`) | Regression test plus full suite | review baseline | No |
| 6 | evidence review | reviewer | `## Review` plus worklog; deep review only for cross-module/public-interface/security/data-loss | review | No |
| 7 | commit + merge + accept | pm commit batch; router + client merge | Post-review batch; one combined ticket | commit + merge+accept | Yes, once |
| 8 | writeback + close | worker lead / reviewer; router closes | Docs index, worklog, board `done` | done | No |

Rules:

- The six framing items are recorded in the Spec: observed behavior, expected
  behavior, expectation source (PRD/TRD/Spec/contract/client confirmation),
  affected modules, acceptance (observed behavior gone and regression retained),
  and severity.
- `osp-problem-definition` is invoked only when the expectation is contested or
  the scope is ambiguous; the grill is not a default Bug ceremony.
- Root cause is written before GREEN; a root cause that points at an invariant or
  a module boundary re-grades the item to T-large at the next boundary.
- The fix scope is strict; an adjacent defect becomes a new Bug linked
  `informed_by`, and a refactor becomes a separate Feature or Architecture item.
- A duplicate links `informed_by` the canonical Bug and closes with
  `duplicate-of K<n>`; an invalid report closes with a reason and creates a
  Feature child if a change is wanted.
- A scope change creates a Feature child (`parent=K<bug>`, `blocked_by` the
  scope-change framing decision); the Bug type does not change.
- `osp-tdd` is the RED/GREEN instrument; `osp-build` is not used for an ordinary
  Bug. Only a multi-step T-large child may use it.
- Review is an evidence check plus a risk-based deep review; the worker lead
  never signs the Bug evidence gate.

## Child delivery (parent: K<n>)

A child Spec or plan carries `parent: K<n>`. Delivery runs `osp-build` or
`osp-implement-spec` in parent-branch mode: commits land on the parent branch
in sequence, the Bug baseline `verify` runs after the child, and no per-child
branch or merge is created. The parent returns to `review`.

## Route checklist (both tiers)

- [ ] Triage recorded type, severity, size, lane, budget, links, and
      capabilities.
- [ ] `K<n>` row is `doing`; `.osp/plan.md` mirrors the criteria.
- [ ] Framing records the expectation source, not just the symptom.
- [ ] RED evidence exists before the fix; the failing output is in the worklog
      and the post-review batch evidence.
- [ ] Root cause is written before GREEN.
- [ ] The fix touches only the root-cause files, the regression test, and
      necessary writeback; adjacent defects are new items.
- [ ] Reviewer evidence check is recorded; the worker lead did not sign it.
- [ ] One merge+accept ticket; the client approved both; the router merged (PM
      in relay).
- [ ] Writeback, docs index, worklog, and the type-aware done gate passed.
- [ ] No server, database, console, or terminal CLI is started.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Size rubric: `../../osp-triage/triage.md`
- Bug Spec template: `templates/spec/bug-spec.md`
- T-large lane: `bug-architecture.md`
- Attention tickets: `/osp-attention`
