# OSP Workflow Protocol

Shared contracts for every OSP route. This directory is a shared-contract
document directory, not a registered skill; the seven workflow skills load it
by path ([ADR 2026-12-11](../../docs/adr/2026-12-11-demote-osp-workflow-to-contract-directory.md)).
Route files define the stages; this file defines the gates and the artifacts
they touch.

## Shared stage pipeline

The seven type workflows (`osp-feature`, `osp-bug`, `osp-refactor`,
`osp-experiment`, `osp-architecture`, `osp-algorithm`, `osp-mvp`) run this
pipeline. Every workflow starts with `/osp-triage`; the type -> workflow table
and the five-signal size rubrics live in `osp-triage`. Route files own the
type-specific stage tables; the numbered gates below are shared.

0. **Load the route lead** — read the role package in order: `SOUL.md`,
   `role.toml`, `SKILL.md`. `direct` delivery: the router (`am`) runs intake
   and hands the item to the worker lead (`pm`); `relay`: the PM is both. A
   decision route loads its decision lead.
0a. **Watchdog** — `/osp-watchdog` before dispatch and at each checkpoint.
0b. **Triggers** — drain `route=am|ticket` from `.osp/triggers.jsonl` with
    `osp_trigger.py list`; route each one before new work.
0c. **Extensions** — read the `Extensions:` line in `.osp/plan.md`; when it
    names ids, run `python scripts/osp_extension.py check`; an invalid enabled
    registry is `BLOCKED: invalid extensions`.
1. **Intake** — triage records type, family, size, decision class, attention
    budget, links, and capabilities; create `K<n>` and move it to `doing`.
2. **Framing** — the client confirms problem, boundaries, and acceptance at
    the framing gate: at least one recorded grill round (or an inherited
    parent framing `D<n>`) and a closed eight-category census. Delivery
    specialists do not open a client channel; their questions go through the
    PM.
3. **Specify** — the worker lead writes the requirement artifact (PRD for
    T-large, Plan + Spec otherwise, Spec alone for T-small) with checkable
    `- [ ]` criteria; a decision lead writes its ADR or Algorithm Note with an
    accepted status.
4. **Session checklist and board** — refresh `.osp/plan.md` with Task / Spec /
    Board / Stage / Type / Owner / Attention budget / Extensions, mirror the
    criteria, and keep `.osp/state.md` and the board row in step.
5. **Role cast** — read `roles/<id>/SOUL.md`, `role.toml`, and `SKILL.md` in
    that order for every specialist under consideration; never dispatch a role
    you have not read.
6. **Capability routing** — read `.osp/capabilities.md`; match the task by
    name/description, preferring an MCP, then a functionally non-overlapping
    plugin or skill, then the OSP fallback; record `capability`, `tool`,
    `fallback`, and `required|optional` in `.osp/plan.md`. A missing required
    capability is `BLOCKED: missing <capability>`. Serena is optional
    (`skills/serena/SKILL.md`; fallback: file reads + grep). Detail:
    `osp-triage` step 6.
7. **Dispatch** — direct-mode handoff with exactly two links (router -> PM,
    PM -> specialist); one delivery work item = one branch = one worktree; a
    failed handoff stops the item; the sender must never start a worker.
8. **Execute** — design specialist -> `engineer` (TDD, RED -> GREEN) ->
    independent `reviewer`; a refactor uses the behavior baseline instead of
    RED/GREEN. Workers produce files and evidence; they never commit.
9. **Review** — the reviewer verifies the worktree against the requirement
    commit, the Spec criteria, and the evidence; the worker lead does no
    self-review.
10. **Commit batch** — the requirement artifact is committed first; after a
    passing review the worker lead commits architecture documents,
    implementation documents, code, then `.osp/` worklogs/board.
11. **Merge** — `/osp-merge`: gate check, mandatory merge ticket, client
    approval, local `--no-ff` merge. Decision routes skip merge.
12. **Accept** — reviewer evidence gate plus the client acceptance gate, per
    the type matrix.
13. **Writeback and close** — update the primary document, the docs index,
    and the worklog; check off every criterion; the board row moves to `done`
    only when the gates pass.
14. **Report** — item, commit hashes, worklog paths, attention touches used
    versus budget, remaining risks.
15. **Never argue with the evidence gate** — finish the unchecked criteria or
    mark stale ones updated; never bypass.

## Document tiers (Feature)

| Tier | Durable artifact | Living project docs | Session mirror |
|---|---|---|---|
| T-small | `docs/specs/<date>-<slug>.md` (canonical Spec template, aim <= 400 words) | Change only when a real decision is made -> ADR | `.osp/plan.md` mirrors the `- [ ]` criteria |
| T-medium | `docs/specs/<date>-<slug>.md` | Update the project-level PRD `features.md`; update the affected SAD views and decision log; add a change TRD when needed | Mirror |
| T-large | Parent Spec + child Specs + ADR(s) | Update the project-level PRD and SAD; add a change TRD and ADRs | Mirror |

- The PRD and SAD are **project-level living documents**; a TRD is per change.
  Never create per-feature copies of the PRD or SAD.
- Document formats and authoring procedures belong to the separate document
  skill. This route only names artifacts and minimum contracts.
- If a project has no PRD or SAD, create the canonical baseline once (six PRD
  files + the SAD skeleton) through the document skill; do not invent a
  lightweight variant.
- A T-medium Spec and PRD written at framing are a baseline; the route's
  document-convergence pass owns the final sync.
- Bug / Experiment T-small document policy belongs to their routes; this table
  is Feature-specific.

## Document tiers (Bug)

| Tier | Durable artifact | Living project docs | Session mirror |
|---|---|---|---|
| T-small | `.osp/plan.md` (primary document; RED evidence and one-line root cause) | Change only when the defect exposes a real decision -> ADR | `.osp/plan.md` |
| T-medium | `docs/specs/<date>-<slug>.md` from `templates/spec/bug-spec.md` | Update the PRD/SAD only when the expectation is undocumented or the root cause changes a convention; add a change TRD when needed | Mirror |
| T-large | Parent Bug Spec + child Bug Specs + ADR(s) | Update the project-level PRD and SAD; add a change TRD and ADRs | Mirror |

- A Bug Spec is a Spec variant (`type: spec`); it is not a new artifact type.
- Root cause is written before GREEN; the regression test stays.

## Document tiers (Refactor)

| Tier | Durable artifact | Living project docs | Session mirror |
|---|---|---|---|
| T-small | Refactor Spec from `templates/spec/refactor-spec.md` (eight sections) | Change the SAD only when the structure changes -> ADR/change TRD | `.osp/plan.md` |
| T-medium | Refactor Spec + targeted inventory | Update the SAD/change TRD only when the structure changes | Mirror |
| T-large | Parent Refactor Spec + change-level TRD + ADR(s) | Update the affected SAD views and decision log at write-back | Mirror |

- A Refactor Spec is a Spec variant (`type: spec`); it is not a new artifact type.
- The eight sections are fixed: goal/non-goals, behavior contract, current
  inventory, target structure, batch plan, baseline evidence, acceptance, and
  review/write-back.
- A refactor is behavior-preserving; a behavior change is a Feature.

## Document tiers (Experiment)

| Tier | Durable artifact | Evidence | Session mirror |
|---|---|---|---|
| T-small | `docs/specs/<date>-<slug>.md` (a diagnostic aims <=500 words) | `experiments/K<n>-<slug>/` plus `evidence.json` | `.osp/plan.md` mirrors the criteria |
| T-medium | `docs/specs/<date>-<slug>.md` from `templates/spec/experiment-spec.md` | Same | Mirror |
| T-large | Full Spec plus a reviewer protocol design review before the run | Same | Mirror |

- Every size gets a durable Spec; `.osp/plan.md` is never the Experiment's
  primary document because the frozen pre-registration must be committed.
- The Spec is `type: spec`; additive front-matter keys are `mode`, `frozen_at`,
  and `protocol_source`.
- The `## Pre-registration` section is committed before the first run; a later
  change is a new Experiment child.
- A standalone Experiment uses `docs/specs/`; a child Experiment uses the same
  location and records `protocol_source: K<parent>`.

## Review matrix (Feature)

| Tier | Default | Mandatory review | If review is skipped |
|---|---|---|---|
| T-small | No review | Client request | Route lead signs the evidence gate (reversible only; in `direct` the router signs after the worker lead's evidence report) |
| T-medium | Worker-lead judgment | Code crosses >1 module or changes a public interface | Route lead signs (reversible only; same rule) |
| T-large | Review | Every child delivery + every ADR/change TRD via `osp-doc-review`; SAD-vs-decision consistency before the decision and after propagation | Never skipped |

- The client may request a review at any time; the route lead dispatches the
  reviewer and records the verdict.
- Reviewer scope: code and documents, with mandatory attention to **module
  coupling** and **data pipelines**. The reviewer does not edit code; findings
  return to the producing role, then are re-checked.
- The verdict lives in the Spec's `## Review` section and the reviewer's
  worklog. A separate report is created only when findings exceed five or
  include a high-severity issue.
- The route lead's evidence sign-off is the Feature-route amendment recorded in
  the SAD runtime view; one-way doors and T-large never skip review.

## Review matrix (Bug)

| Tier | Default | Mandatory review | If review is skipped |
|---|---|---|---|
| T-small | Reviewer evidence check | Always | Never skipped |
| T-medium | Reviewer evidence check | Always; deep code review when cross-module, public interface, security, or data loss | Never skipped |
| T-large | Reviewer evidence check + design review | Always; every child delivery and every ADR/change TRD via `osp-doc-review`; SAD-vs-decision consistency before the decision and after propagation | Never skipped |

- The evidence check verifies RED failed before, GREEN passes, the regression
  test exercises the root cause, and the diff contains only root-cause files,
  the test, and necessary writeback.
- The worker lead never signs the Bug evidence gate.

## Review matrix (Refactor)

| Tier | Default | Mandatory review | If review is skipped |
|---|---|---|---|
| T-small | Refactor lens | Always | Never skipped |
| T-medium | Refactor lens | Always | Never skipped |
| T-large | Refactor lens + design review + integrated acceptance | Always; every batch, the change TRD/ADR, and the parent result | Never skipped |

- The refactor lens checks behavior preservation (the baseline is green before
  and after; public assertions did not change), the structure goal (deletion
  test, coupling/locality), scope discipline (no behavior change or drive-by
  fix), and rollback.
- A behavior change is a Blocker; re-triage to `osp-feature`.
- `osp-doc-review` checks the Refactor Spec, change TRD, ADR, and SAD before the
  target decision and after propagation at T-large.
- The worker lead never signs the refactor evidence gate.

## Review matrix (Experiment)

| Tier | Default | Mandatory | If skipped |
|---|---|---|---|
| T-small | Reviewer evidence check | Always | Never skipped |
| T-medium | Reviewer evidence check | Always | Never skipped |
| T-large | Reviewer evidence check plus a protocol design review before the run | Always | Never skipped |

- The evidence check verifies the frozen pre-registration commit, instrument
  RED/GREEN, candidate sanity, a reproducible run record, analysis adherence,
  no cherry-picked runs, and no product code.
- The worker lead never signs the Experiment evidence gate. Deep code review is
  not part of the route; promoting an instrument to the product test suite
  creates a Feature child.

## Review timing and depth

| Depth | Lenses | When |
|---|---|---|
| `quick` | Blind + Acceptance (+ Spec) | After a green slice; optional and non-blocking |
| `thorough` | All six (Blind, Edge, Verification, Acceptance, Standards, Structure) | After implementation and tests are green, before merge; mandatory for cross-module, public-interface, security, data-loss, or T-large work |

- `osp-doc-review` runs before the architecture decision and again after
  propagation; it checks the SAD against the latest accepted decision and the
  ADR plain-language summary.
- Never use a red tree for the gate review.
- T-large child and integrated review details live in the architecture lane
  routes.

## Severity and response

| Severity | Meaning | Gate |
|---|---|---|
| Blocker | Correctness, security, data loss, public-interface break, missing verification, one-way-door violation | Blocks merge and acceptance |
| High | Module boundary/coupling violation, data-flow error, missing required Spec behavior, critical test gap | Blocks acceptance |
| Medium | Maintainability, edge case, performance risk, convention violation | Fix or defer with an owner |
| Low | Naming, style, minor duplication, optional improvement | Record or defer |

- `false` / `maybe-false` are verification conclusions, not severities.
- The producing role follows `osp-receive-review`; the reviewer does not edit
  code.
- No open Blocker/High at merge; no open High at acceptance; every Medium is
  fixed or deferred with an owner.

## Commit request

Every commit goes through `.osp/commit-request.json`:

```json
{
  "role": "engineer",
  "item": "K43",
  "session": "docs/specs/<file>.md",
  "message": "feat: ...",
  "files": ["exact/path"],
  "evidence": "command -> result",
  "status": "approved"
}
```

- **Delivery routes.** The producing role reports its files and evidence to the
  worker lead; the worker lead writes the request on the producing role's
  behalf (the `role` field names the producer), reviews scope, files, evidence,
  and item state, then sets `status: approved` and executes the commit. One
  request per commit; the reviewer's PASS verdict is cited in the evidence of
  the post-review batch. The producing roles never run `git commit`.
- **Decision routes.** The decision lead writes its own request, reviews it
  against the reviewer verdict and the client decision, and commits its
  documents; there is no code commit.
- **State commits.** The worker lead writes `.osp/` worklog, board, and plan
  commits with its own role id; they carry no source or document content.
- A refusal is expected behavior; never use `--no-verify`.

## Delivery commit flow (requirement first, post-review batch)

A delivery item uses one branch and one worktree; its commits are owned by the
worker lead, not by each producing role:

1. **Requirement commit.** After the framing gate, the worker lead commits the
   requirement artifact: the PRD for a T-large item, or Plan + Spec (the Spec
   alone for T-small). This commit is the review baseline; the producer is
   `pm`.
2. **Work without commits.** Design documents, implementation documents, code,
   tests, and worklogs stay in the worktree. The reviewer reviews the worktree
   against the requirement commit (`base:<req-sha>`), including untracked
   files.
3. **Post-review batch.** Only after the reviewer verdict has no open
   Blocker/High and the client gates that apply have passed, the worker lead
   commits in this order:
   1. architecture documents (ADR/TRD/SAD deltas; producer `architect`);
   2. implementation documents (the finalized Spec/plan; producer `pm` or the
      named design role);
   3. code and tests (producer `engineer`);
   4. `.osp/` worklogs, board, and plan (producer `pm`).
4. **Review failure.** No batch is committed; the worker lead takes the
   findings, presents any client decision if needed, and re-runs the worker
   chain. A scope change returns to framing and produces a new requirement
   commit.
5. **Hand-off to the router.** The worker lead records the done signal with the
   branch head, the commit list, the worklog paths, and the reviewer verdict;
   in `direct` the router then runs the merge queue.

Decision routes keep stage-boundary document commits; they have no code, no
requirement/batch split, and no merge.

## Worklog and docs index

- Worklog: `.osp/roles/<id>/worklog.jsonl`, append-only. The schema v2 field
  table, the write discipline, and the sanctioned consumers are owned by
  `skills/osp-worklog/SKILL.md`; legacy records are read via
  `scripts/osp_worklog.py`, never rewritten.
- Every role appends its worklog after its task. In a delivery item the
  worklogs reach git in the post-review `.osp/` batch; the batch's evidence
  cites the artifact commit hashes. Decision routes commit their worklog with
  the document write-back, never later than close.
- Docs index: `.osp/docs/index.jsonl` is derived from document front-matter.
  After a document commit, rebuild and check with
  `python scripts/osp_docs_index.py rebuild` and `check`.

## Commit messages

- Conventional Commits in English: `type(scope): subject`; imperative, <=72
  characters, no period.
- Types: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`, `perf`, `build`,
  `ci`.
- Body explains what and why, not how; footer `Refs: K<n>`; a one-way door adds
  `BREAKING CHANGE:`.
- No emoji or AI attribution; one module per commit.
- `osp_commit_gate.check_commit_message` is reserved for this rule. Enforcement
  is deferred to the hook change; the deferral is recorded in the review/PR ADR.

## Stage PR (review artifact)

- The stage PR is a review artifact, never a merge mechanism. It never
  authorizes a hosted merge; `Merge and accept` is the only integration path.
- One PR per parent `K<n>`; each commit batch updates it and sends the router
  a stage delta (base -> head). The working branch is created from `main` or
  `master`, never from another working branch.
- The router's first pass decides "ready for the client" — scope, files,
  evidence, risk, one-way door — not a deep code review; the merge gate
  remains a separate integration check.
- Contract owner: `skills/osp-pr/SKILL.md` (PR form, L0 local package vs L1
  remote, PR body fields, first-pass checklist).

## Worker-lead state commits

- The worker lead writes kanban, plan, and parent-Spec child-index changes as a
  request with its own role id (`pm`), inside the post-review `.osp/` batch or
  as a relay state commit.
- A state commit contains no source or document content.
- Content commits name their producing role. The worker lead writes and
  approves each request for the producing role and executes the commit; the
  reviewer's verdict is the independent check. The relay PM's own requirement
  document commit is checked by the client's framing gate.
- One writer per file; the worker lead holds the kanban/inbox lock.

## Branch model

- **Rule: one delivery work item = one branch = one worktree.** The router
  creates the item branch (`feat/K<n>-<slug>`, `fix/K<n>-<slug>`,
  `refactor/K<n>-<slug>`, `exp/K<n>-<slug>`, or `mvp/K<n>-<slug>` as the type
  dictates) and one worktree; every delivery worker (PM, architect,
  algo-designer, engineer, reviewer) works in that same worktree, serially;
  per-role session child branches are retired for delivery work.
- One parent Feature has one branch; child Feature Ks commit sequentially on
  that branch; the parent merges once at close. Do not open a branch per child.
- Two writers must not touch the same file on the branch at the same time; the
  worker lead serializes the worker chain.
- One Bug has one branch; a T-large parent keeps one branch with sequential
  child commits and one merge. Up to three T-small Bugs in the same subsystem
  may share one merge+accept checkpoint; each keeps its own commits and
  regression test.
- One Algorithm parent uses `algo/K<n>-<slug>`; its child Experiments commit
  sequentially on that branch and the parent merges once at close.
- A standalone Experiment uses `exp/K<n>-<slug>` and merges once at close,
  folded into the verdict/writeback; the verdict ticket authorizes the merge.
  A child Experiment never opens its own branch.
- Parent-branch mode: a child Spec/plan carries `parent: K<n>`; delivery
  commits land on the parent branch, the parent verification runs after the
  child (Bug baseline `verify` or the Feature project suite), and no child
  branch or per-child merge is created.
- A refactor uses `refactor/K<n>-<slug>`; a T-large refactor keeps one branch
  with expand -> migrate -> contract tickets and one merge. No child Ks.
- An MVP uses `mvp/K<n>-<slug>`; its foundation and vertical-slice Feature
  children commit sequentially on that branch; the parent merges once at close.
- In `direct` the router creates the item branch and worktree before the PM
  handoff; in `relay` the PM creates the branch. Relay defaults to no separate
  worktree: sub-agents run serially in the work-item working tree.
- Decision routes produce documents only: no work-item branch, no worktree, no
  merge. They commit on the current working branch.
- Every working branch is based on `main`/`master`, never on another working
  branch.

## Merge queue and cross-work-item refresh

- The router is the single merge queue. One merge lands on an integration
  branch at a time; no concurrent merges. The worker lead's done signal opens
  the queue; the worker lead never merges in `direct`.
- The first pass records the integration head SHA as `base:<sha>` in the merge
  ticket evidence. If the head moves after the first pass, the ticket is stale:
  refresh, re-run the verification and the first pass, and update the evidence.
  The router refuses a stale base; it is not a judgment call.
- Refresh is merge-forward; never rebase, force-push, or rewrite a reviewed
  branch. The dispatch rule "never dispatch two tasks that touch the same
  file" is a pre-check; the merge gate re-checks the candidate diff against
  the current integration head.
- A T-small Bug batch merges one branch at a time in dependency order, then
  regression risk (highest first), then item id; Bugs that touch the same file
  or test surface cannot share a checkpoint.
- Gate commands, preconditions, and the refusal table: `skills/osp-merge/SKILL.md`.

## T-large architecture lane gates

Feature and Bug T-large use the same evidence chain:

```text
scan -> design review -> client decision -> decomposition -> child delivery
     -> propagation -> post-propagation design review -> integrated acceptance
     -> merge -> writeback -> close
```

- **Scan**: `osp-architecture-scan` (`full`; Bug also `impact`) writes
  `.osp/context/scans/K<n>-*.md` with `file:line` and a receipt; no scan, no
  design.
- **Design review**: `osp-doc-review` checks all durable documents,
  SAD-vs-latest-decision consistency, and the ADR plain-language summary; no
  open Blocker/High.
- **Decision**: the client decides the one-way doors; the ticket references the
  ADR summary and does not duplicate it.
- **Decomposition**: `osp-decompose` enforces vertical slices,
  T-small/T-medium children, `parent`, `covers`/`verify`, one parent branch, and
  no pure refactor child.
- **Child delivery**: `osp-build`/`osp-implement-spec` parent-branch mode; the
  Bug baseline `verify` or the Feature project suite stays green after every
  child.
- **Propagation**: `osp-propagate` updates the change TRD, SAD
  views/decision log, ADR links, docs index, and module map; run
  `python scripts/osp_sad_check.py` only when the SAD version pair moves.
- **Post-propagation review**: `osp-doc-review` again; no open Blocker/High.
- **Integrated acceptance**: `osp-integrated-acceptance` builds the evidence
  table, runs the full suite, checks the SAD/change-TRD updates, and prepares
  the merge+accept ticket; `osp-merge` merges.

## Refactor lane gates

A refactor is delivery work with a behavior-preservation contract:

```text
intake -> framing + Refactor Spec -> inventory/scan -> behavior baseline
     -> target design -> target decision (T-large/one-way) -> batches
     -> verify + refactor review -> propagation/post review (T-large)
     -> integrated acceptance -> merge -> writeback -> close
```

- T-small/T-medium use `refactor-agile.md`: a targeted inventory, a target, and
  expand/migrate/contract batches; T-small batches the target into acceptance.
- T-large uses `refactor-architecture.md`: full scan, behavior baseline,
  `osp-codebase-design` + `osp-architecture-design`, `osp-doc-review`, a target
  ticket when one-way, expand-contract tickets on one branch,
  `osp-propagate`, post-propagation review, and `osp-integrated-acceptance`.
- `osp-baseline` mode `refactor` records and verifies the behavior contract; a
  red baseline blocks the refactor.
- `osp-decompose` is not used; a refactor is one Spec with tickets, never child
  Ks. Feature/Bug can link a standalone refactor only through
  `blocked_by`/`informed_by`.
- A behavior change or a public API/schema/data change exits the refactor
  workflow: Feature or Architecture plus delivery.

## Handoffs (Bug children)

- A non-deterministic Bug creates an Experiment child: `parent=K<bug>`,
  `blocked_by=K<bug>`. The Bug stays `blocked` with the wake condition
  "Experiment returns a cause or a deterministic signature", then resumes RED.
- A scope change creates a Feature child: `parent=K<bug>`, `blocked_by` the
  Bug's scope-change framing decision. The Bug type never changes in place; the
  Bug stays `blocked` with the wake condition "Feature child accepted" and
  closes after that child.
- A derived defect is a new Bug linked `informed_by`, outside the current fix
  scope.
- A duplicate links `informed_by` the canonical Bug and closes with
  `duplicate-of K<n>`.

## Handoffs (Experiment children)

- An Algorithm validation child records `protocol_source: K<algorithm>`; if it
  stays within the parent's approved protocol envelope (metric, direction,
  threshold, stopping rule, budget), it adds no human protocol touch. A change
  opens a new protocol ticket.
- A Feature spike child records `parent=K<feature>`; its result returns to the
  Feature's decision; a scope change follows the Feature's size/architecture
  path.
- A Bug diagnostic child is capped at T-medium; a T-large diagnosis re-grades
  the parent Bug to T-large and enters the Bug architecture lane. The diagnostic
  finding is reviewer-signed; the Bug acceptance is the human gate.
- A standalone Experiment is its own parent and carries its own 2–3 touches.

## Experiment freeze and evidence

- The validation lane commits the Spec with `## Pre-registration` before the
  first run; front-matter records `frozen_at: <commit>`.
- Instrument evidence is three-layered: a known-answer RED/GREEN test, a
  determinism check, and a candidate-implementation sanity check.
- `experiments/K<n>-<slug>/` holds the instrument, analysis, results, and
  `evidence.json`; large or sensitive raw data lives in
  `.osp/experiments/K<n>/runs/` (gitignored) with hashes in the manifest.
- `experiments/` is excluded from the product build; product dependency
  manifests are unchanged.
- A diagnostic finding enum is `cause-found | signature-found | not-reproduced`;
  a validation verdict enum is `adopt | reject | iterate | inconclusive`.

## P0 containment (Bug)

- When the mainline is already red, a containment revert or fix-forward merge is
  allowed without RED for the revert itself.
- Re-landing the fix requires RED -> GREEN; review and acceptance are never
  skipped.
- The containment merge is the only exception to "one merge per parent" and
  counts against the T-large budget (3-4 touches with containment).

## Placement self-check (required)

Every role that receives a stage — by direct-mode handoff or by an L0 brief —
runs the placement self-check first, before any stage work:

1. Verify the session's workspace maps to the work item: the correct
   repository and the work-item branch (`feat/K<n>-<slug>` and its type
   variants), never `main`.
2. If the worktree or the work-item branch is missing, ask the user whether
   to create it with `orca worktree create` (workspace name `K<n>-<slug>`,
   explicit branch name). Never create a worktree or a branch silently.
3. If the session sits on the wrong checkout (for example the main checkout),
   switch to the item's workspace, or ask the user when it cannot switch.
4. Record the outcome in the role worklog.

The item's workspace is an Orca worktree whose placement follows Orca's own
project settings; the `orca worktree create` receipt is the truth, and OSP
never validates drives or roots. In `direct` delivery the router pre-creates
the item workspace before the PM handoff as an optimization; every receiving
role's self-check is the fallback. In `relay` the PM creates the
branch and the self-check is the only gate.

## Stage handoff

- The handoff is the route lead's `@` message plus the primary-document path,
  the stage checklist, and the next role's task brief.
- In `direct` delivery the handoff chain has exactly two links: **router ->
  PM** and **PM -> specialist**. Each is a direct-mode handoff delivered to the
  target bot with `orca orchestration send --to bot:<name> --type handoff
  --item K<n> --chat new --subject ... --body-file <brief> --json`. The bot
  takes over in its own chat; the sender must never start a worker for that
  role. The router never sends to a delivery specialist.
- In a decision route the decision lead hands off to its reviewer (or calls it
  as a sub-agent in `relay`) and presents its own decisions.
- A failed handoff stops the item: mark it `blocked`, record the failure, and
  report to the client. There is no worker, L0 sequential, or self-execution
  fallback.
- No separate handoff file; the primary document and worklog are the truth.
- A fresh role session must be able to continue from the primary document, the
  worklog, and the handing lead's message without reading old chat.

## Stage convergence and handoff budget

- A route may define a convergence stage at the end of a design stage. Design
  sub-steps produce deltas; they do not edit downstream living documents. The
  deltas accumulate in the change TRD's `## Downstream deltas` section or the
  route's named delta list.
- Convergence is one pass per document: one Spec sync, one PRD sync, one
  change-TRD/SAD finalization, and one review. Each document still has one
  writer.
- Agent handoff budget: the worker lead dispatches a role at most twice per
  stage — one initial dispatch and one batched revision. Consecutive skills for
  the same owner in one stage run in the same dispatch. A third dispatch
  requires a named new decision or a client ticket; it is not a worker-lead
  judgment call. In a decision route the same budget belongs to the decision
  lead.
- The worker lead batches every review finding into the single revision brief.
  It does not re-dispatch a role per finding or per document consequence.
- A document owner applies a consequence already settled by a confirmed rule
  and records the source. Only a missing or contradictory rule opens a
  cross-role question.
- The `osp-triage` attention budget counts client touches; this handoff budget
  counts agent dispatches. They are separate budgets.

## Lead roles

OSP has three lead roles. The **route lead** is whoever owns the current
route's process; the protocol below names the specific lead.

| Route family | `direct` (multi-agent) | `relay` (single agent) |
|---|---|---|
| Delivery: feature, bug, refactor, experiment, mvp | **router** = `am`; **worker lead** = `pm` | **router and worker lead** = `pm` |
| Decision: architecture, algorithm | **decision lead** = `architect` / `algo-designer` (user-initiated) | **decision lead** = the same role |

- **Router** — delivery routes only. Runs intake/triage, creates the work item
  and the one item branch/worktree, hands the whole item to the worker lead,
  drains external triggers, owns the merge queue, and closes the item after the
  client's merge/accept gate. It routes no specialists, frames no requirement,
  and makes no product, architecture, or algorithm decision.
- **Worker lead** — `pm` for every delivery route in both modes. Owns the item
  from framing to the done signal: the single delivery-route client interface,
  the requirement document, specialist dispatch, the review loop, the commit
  batch, and the worklog. In `relay` it also carries the router duties.
- **Decision lead** — `architect` for architecture, `algo-designer` for
  algorithm. The user starts a decision item with this role directly; it runs
  intake through close, presents its own decision questions, commits its own
  documents, and has no router, worker lead, code merge, or separate
  acceptance gate.
- Mechanical checks stay in `osp_commit_gate`, `osp_merge_gate`, and the
  scripts; the reviewer and the client gates stay independent. No lead accepts
  its own work except the relay PM, which still cannot sign the reviewer's
  evidence.

## Client interaction modes

- `.osp/plan.md` carries `client_interaction: relay|direct`; the router (or the
  relay PM) sets it at triage; the default is `direct` (the common multi-agent
  host). A single-agent host sets `relay`.
- **Delivery routes** (`feature`, `bug`, `refactor`, `experiment`, `mvp`): the
  **worker lead (PM)** is the single client interface. It presents requirement,
  design-consequence, review-outcome, and scope questions, and it relays a
  specialist's prepared round verbatim when one is needed. A specialist never
  opens a client channel in a delivery item; its questions go to the PM.
- **Decision routes** (`architecture`, `algorithm`): the **decision lead**
  presents its own questions directly to the user; no router or worker lead
  relays.
- **Router-level tickets** (branch/workspace, merge approval, blocked item):
  the router presents in `direct`; the relay PM presents because it is also the
  router.
- **Presentation fields.** The PM's own round is `proxy: false`; a round it
  relays is `presented_by: pm`, `proxy: true`. The decision lead's own round is
  `proxy: false`. The PM may not rewrite, reorder, or add options to a relayed
  round.
- **Fallback.** When the owner cannot present, the route lead presents verbatim
  and the ticket records `presented_by: <lead id>` and `proxy: true`; never
  silent.
- **Budget.** The role asks within the item's attention budget and an active
  slot; the route lead reserves/releases slots and resolves conflicts.
- Files are the truth: the presenting lead writes the Q&A to the note/worklog;
  leads read files, not another agent's chat.

## Extension interface

- `.osp/extensions.json` (schema version 1) is the declarative registry for
  software-engineering disciplines. There is no executable hook and
  **no eighth work type**.
- Stage 0 reads the `- Extensions: <id>, ...` line in `.osp/plan.md` (`none`
  by default); only enabled entries apply, and an unknown enabled id is an
  error. `python scripts/osp_extension.py check` validates the registry; an
  invalid enabled registry is `BLOCKED: invalid extensions`; `list` shows each
  entry as `enabled` or `available`.
- Allowed stages: `framing`, `specify`, `architecture`, `execute`, `review`,
  `accept`, `close`. A matching stage adds the enabled `checks`, applies the
  `documents` requirements, and loads the `skill`; `advisory` adds items only,
  `required` blocks once enabled.
- The validator and the registry never execute code or edit files.
- Contract owner: `skills/osp-extension/SKILL.md` (registry schema,
  activation, stage-application table, adding a discipline); templates live in
  `templates/extension/`.

## Triggers, threads, and channels

- Every external event enters through `python scripts/osp_trigger.py ingest`
  and is appended to `.osp/triggers.jsonl`. The trigger script never edits
  source files, the inbox, or the board.
- A **thread** is the event stream for one work item or one external thread
  (PR, IM topic, CI run). The record carries `thread`; a worker is subscribed
  to its work item's thread. Parallel workers on the same thread see the same
  events; they do not talk point-to-point.
- A **channel** is an adapter (Trae chat, IM, GitHub, CI, scheduler). It
  supplies `source` and `channel`; the route lead is the router for external
  events and intake. Delivery items speak to the client through the PM; a
  decision item through its decision lead; a worker never talks to an external
  channel it does not own.
- **Fast path**: `osp_trigger.py` checks source, duplicate external id, item
  state, and human-required, then routes `worker | am | ticket | drop`. The
  route lead drains `route=am|ticket` at SessionStart, dispatch, and
  checkpoints.
- **Full-duplex**: an instruction that arrives while a worker runs is ingested
  as `kind=instruction` and queued on the thread; the route lead acknowledges
  it and the running worker is not killed. The worker picks it up at its next
  checkpoint, or the route lead sends a bounded message. An instruction that
  changes scope or acceptance is re-triaged as a ticket, not appended.
- The route lead includes the latest thread events in the worker brief; the
  brief stays bounded.

## Merge and accept

- Order: review gate -> commit batch -> worker-lead done signal -> merge+accept
  ticket -> merge -> writeback -> close.
- One merge+accept ticket; the client approves both in one checkpoint; the
  router merges the parent branch; writeback and close follow. In `relay` the
  PM is also the router and performs the same steps. Preconditions and gate
  commands: `skills/osp-merge/SKILL.md`.
- T-small may batch framing into the same checkpoint. T-medium/T-large keep
  framing separate. A Bug and a refactor share merge and acceptance in one
  ticket at every tier; T-small Bugs may batch framing, merge, and acceptance
  in one checkpoint.
- Never auto-merge; silence blocks.

## Writeback and close

- The writeback set — change TRD links, SAD views/decision log, CONTEXT,
  README/module map, docs index rebuild, stale-reference sweep — is owned by
  `osp-propagate`; a new decision becomes an ADR first, never an in-place
  rewrite of a decided document.
- Close only after merge + acceptance + writeback, with no open High/Medium;
  the board row moves to `done` only when the gates pass (see Done gate).

## Size history and route switching

- Re-grade only at: intake, after product definition, after architecture design,
  at child decomposition.
- Any role may raise a size signal; the worker lead re-grades with
  `../osp-triage/triage.md` (the decision lead for a decision item) and
  records `size_history` in the primary document front-matter and the worklog.
- Upgrade preserves committed artifacts and switches at the next stage boundary.
  T-small -> T-medium adds the missing living-doc/Spec work; T-medium -> T-large
  stops before implementation and enters the architecture lane on the same work
  item.
- Downgrade is allowed only before architecture design starts.
- A child Feature cannot be T-large; re-decompose the parent instead.
- Bug re-grade boundaries: intake, after framing, after the RED root cause (and
  after impact analysis for T-large), at child decomposition; see
  `../osp-triage/triage.md`.
- A child Bug cannot be T-large; re-decompose the parent.

## Done gate and parent

- Type-aware: a Feature checks its Spec criteria; a Bug checks RED reproduction,
  GREEN regression, root cause, and no unrelated changes (a T-large Bug also
  checks the mainline baseline and integrated acceptance); a refactor checks the
  behavior baseline, the structure goal, and the refactor lens (a T-large
  refactor also checks the tickets and integrated acceptance); an
  Experiment checks the frozen pre-registration, instrument evidence, a
  reproducible result, and the recorded verdict/finding (a child also updates
  its parent document); an Architecture/Algorithm row checks its accepted
  document; legacy keeps the old rule.
- Parent done = all children done + parent Spec's integration criteria checked +
  living PRD/SAD/ADR updated (plus a change TRD when needed) + docs index
  rebuilt + client integrated acceptance + writeback. The router moves the row
  to `done` only when the gates pass (`relay`: the PM; a decision lead closes
  its own item). Never hand-edit the board.

## Decision workflows (Architecture / Algorithm)

All seven types have a route file. Architecture and Algorithm are decision
workflows: their routes are
`skills/osp-architecture/routes/architecture-decision.md` and
`skills/osp-algorithm/routes/algorithm-decision.md`. The user starts them
directly with the decision lead (`architect` or `algo-designer`); there is no
router or worker lead above it. They have no execute/review code segment and no
merge; the client decision is the acceptance. Their stages are owned by those
route files, not by a generic fallback.
