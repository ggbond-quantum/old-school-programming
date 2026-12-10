# OSP Workflow Protocol

Shared contracts for every OSP route. Route files define the stages; this file
defines the gates and the artifacts they touch.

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
| T-small | No review | Client request | Front role signs the evidence gate (reversible only) |
| T-medium | Front-role judgment | Code crosses >1 module or changes a public interface | Front role signs (reversible only) |
| T-large | Review | Every child delivery + every ADR/change TRD via `osp-doc-review`; SAD-vs-decision consistency before the decision and after propagation | Never skipped |

- The client may request a review at any time; the front role dispatches the
  reviewer and records the verdict.
- Reviewer scope: code and documents, with mandatory attention to **module
  coupling** and **data pipelines**. The reviewer does not edit code; findings
  return to the producing role, then are re-checked.
- The verdict lives in the Spec's `## Review` section and the reviewer's
  worklog. A separate report is created only when findings exceed five or
  include a high-severity issue.
- The front role's evidence sign-off is the Feature-route amendment recorded in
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
- The front role never signs the Bug evidence gate.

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
- The front role never signs the refactor evidence gate.

## Review matrix (Experiment)

| Tier | Default | Mandatory | If skipped |
|---|---|---|---|
| T-small | Reviewer evidence check | Always | Never skipped |
| T-medium | Reviewer evidence check | Always | Never skipped |
| T-large | Reviewer evidence check plus a protocol design review before the run | Always | Never skipped |

- The evidence check verifies the frozen pre-registration commit, instrument
  RED/GREEN, candidate sanity, a reproducible run record, analysis adherence,
  no cherry-picked runs, and no product code.
- The front role never signs the Experiment evidence gate. Deep code review is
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

- The producing role writes the request; the front role reviews scope, files,
  evidence, and item state, then sets `status: approved`.
- The producing role stages exactly `files` and commits. In L0 sub-agent
  transport the front role executes the commit; the request role and worklog
  attribution do not change.
- A refusal is expected behavior; never use `--no-verify`.

## Worklog and docs index

- Worklog: `.osp/roles/<id>/worklog.jsonl`, append-only. Schema v2 fields:
  `date` (minute-stamp), `role_id`, `item`, `summary`, `files`, `commit`,
  `evidence`, `session`, `spec`, `orca_session_id`, `worktree_id`,
  `decision`. The schema, write discipline, and consumers are owned by
  `skills/osp-worklog/SKILL.md`; legacy records are read via
  `scripts/osp_worklog.py`, never rewritten.
- Each stage produces an artifact commit and a worklog commit. The worklog
  commit's evidence cites the artifact commit hash. Worklog commits may be
  batched at a checkpoint, never later than close.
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
- The working branch is created from `main` or `master`; never from another
  working branch.
- One PR per parent `K<n>`; each stage's commits update it and send the front
  role a stage delta (base -> head).
- L0 uses a local PR package (branch + base/head + PR body + front-role review
  request); L1/remote uses a real PR under the same contract.
- PR body: Summary, Evidence, Merge Danger (door + blast radius), Spec/ADR
  links, commit list, review verdict; title follows Conventional Commits.
- Front-role first pass: scope, files, evidence, risk, one-way door. Approve and
  continue, or open a decision ticket; silence blocks.
- The front role reviews both the PR and the branch merge; the merge gate
  remains a separate integration check.

## Front-role state commits

- The front role writes kanban and parent-Spec child-index changes as a request
  with its own role id (`am` or `pm`).
- The front role approves its own process commit; the request must contain no
  source or document content.
- Content commits name their producing role. When the producer is the front
  role (for example PM's Spec), the client's framing gate is the check; code
  commits always come from a non-front producing role.
- One writer per file; the front role holds the kanban/inbox lock.

## Branch model

- One parent Feature has one branch (`feat/K<n>-<slug>`); child Feature Ks commit
  sequentially on that branch; the parent merges once at close.
- Do not open a branch per child; that produces N merge gates for one
  requirement.
- Two writers must not touch the same file on the branch at the same time.
- One Bug has one branch (`fix/K<n>-<slug>`); a T-large parent keeps one branch
  with sequential child commits and one merge.
- Up to three T-small Bugs in the same subsystem may share one merge+accept
  checkpoint; each keeps its own commits and regression test.
- One Algorithm parent uses `algo/K<n>-<slug>`; its child Experiments commit
  sequentially on that branch and the parent merges once at close.
- A standalone Experiment uses `exp/K<n>-<slug>` and merges once at close,
  folded into the verdict/writeback; the verdict ticket authorizes the merge.
- A child Experiment never opens its own branch; it commits on the parent's
  single branch and never merges separately.
- Parent-branch mode: a child Spec/plan carries `parent: K<n>`; `osp-build` and
  `osp-implement-spec` commit on the parent branch, run the parent verification
  after the child (Bug baseline `verify` or the Feature project suite), and
  never create a child branch or per-child merge.
- Ticket integration in L1: each bot session runs in one child branch of the
  work item's branch, named `<work-item-branch>/<role>-s<n>`, never on `main`
  directly. One child branch belongs to exactly one bot session and is never
  reused; after integration its worktree is released or removed. `osp-merge`
  integrates a child branch into the work-item branch, not into `main`. Only
  the work-item branch merges to `main`, once at close. A child (`parent: K<n>`)
  never gets a worktree or a ticket-level merge.
- A refactor uses `refactor/K<n>-<slug>`; a T-large refactor keeps one branch
  with expand -> migrate -> contract tickets and one merge. No child Ks.
- An MVP uses `mvp/K<n>-<slug>`; its foundation and vertical-slice Feature
  children commit sequentially on that branch; the parent merges once at close.
- The front role creates the work-item branch from `main`/`master` before the
  first dispatch.
- Relay defaults to no worktree: sub-agents run serially in the work-item
  working tree. When parallel writers need isolation, the front role runs the
  placement self-check, asks the user, and creates each worktree with
  `orca worktree create`; the receipt path is its placement, and the front
  role merges and cleans it up.
- Every working branch is based on `main`/`master`, never on another working
  branch.

## Merge queue and cross-work-item refresh

- The front role is the single merge queue. One merge lands on an integration
  branch at a time; no concurrent merges to `main`/`master` or to a work-item
  branch.
- Before a merge ticket, refresh the candidate by merging the current
  integration head into it (merge-forward), resolve conflicts on the candidate,
  and re-run its verification. Do not rebase, force-push, or rewrite a reviewed
  branch; the refresh adds commits and keeps the reviewed range auditable.
- The first pass records the integration head SHA as `base:<sha>` in the merge
  ticket evidence. If the head moves after the first pass, the ticket is stale:
  refresh, re-run the verification and the first pass, and update the evidence.
  The front role refuses a stale base; it is not a judgment call.
- The dispatch rule "never dispatch two tasks that touch the same file" is a
  pre-check; the merge gate re-checks the candidate diff against the current
  integration head. Same-file or same-module work items serialize; the later
  item waits or splits.
- A T-small Bug batch merges one branch at a time in dependency order, then
  regression risk (highest first), then item id. After each merge, refresh the
  next branch and re-run its regression and the suite. Bugs that touch the same
  file or test surface cannot share a checkpoint; the later Bug waits for the
  next checkpoint. The batch ticket lists the order and the `base:<sha>` for
  each branch.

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
never validates drives or roots. In `direct` mode the AM bot pre-creates the
item workspace before handoff as an optimization; the self-check is the
fallback. In `relay` mode there is no AM and the self-check is the only gate.

## Stage handoff

- The front role's `@` message plus the primary-document path, the stage
  checklist, and the next role's task brief is the handoff.
- In `direct` mode the handoff is a direct-mode handoff delivered to the owning
  role's bot: `orca orchestration send --to bot:<name> --type handoff --item
  K<n> --chat new --subject ... --body-file <brief> --json`. The bot takes over
  in its own chat; the front role must never start a worker for that role.
- A failed handoff stops the item: mark it `blocked`, record the failure, and
  report to the client. There is no worker, L0 sequential, or self-execution
  fallback.
- No separate handoff file; the primary document and worklog are the truth.
- A fresh role session must be able to continue from the primary document, the
  worklog, and the front-role message without reading old chat.

## Stage convergence and handoff budget

- A route may define a convergence stage at the end of a design stage. Design
  sub-steps produce deltas; they do not edit downstream living documents. The
  deltas accumulate in the change TRD's `## Downstream deltas` section or the
  route's named delta list.
- Convergence is one pass per document: one Spec sync, one PRD sync, one
  change-TRD/SAD finalization, and one review. Each document still has one
  writer.
- Agent handoff budget: the front role dispatches a role at most twice per
  stage — one initial dispatch and one batched revision. Consecutive skills for
  the same owner in one stage run in the same dispatch. A third dispatch
  requires a named new decision or a client ticket; it is not a front-role
  judgment call.
- The front role batches every review finding into the single revision brief.
  It does not re-dispatch a role per finding or per document consequence.
- A document owner applies a consequence already settled by a confirmed rule
  and records the source. Only a missing or contradictory rule opens a
  cross-role question.
- The `osp-triage` attention budget counts client touches; this handoff budget
  counts agent dispatches. They are separate budgets.

## Front role

- The **front role** is the client's account entry and process owner for the
  session: `am` in `direct` (multi-agent), `pm` in `relay` (single agent).
- Route tables and checklists that name `AM` mean the front role: read `pm` in
  `relay`, `am` in `direct`.
- It sets the mode at triage, keeps the board/plan/state, schedules attention,
  creates the work-item branch, builds briefs and dispatches, does the commit
  and merge first pass, merges after the client approves, and closes the item.
- Mechanical checks stay in `osp_commit_gate`, `osp_merge_gate`, and the
  scripts; the reviewer and the client gates stay independent. The front role
  never accepts its own work.

## Client interaction modes

- `.osp/plan.md` carries `client_interaction: relay|direct`; the front role
  sets it at triage; the default is `direct` (the common multi-agent host). A
  single-agent host sets `relay`.
- **Scope.** Every specialist client-facing stage: requirements (pm,
  ux-designer, b-analyst), architecture decisions (architect), and algorithm
  protocol (algo-designer). The front role keeps intake, dispatch, slot
  scheduling, and merge/accept.
- **`direct`** (a multi-agent host with a channel per role, such as an Orca bot
  Home): the owning role presents its question in its own channel, records the
  answer in the note and worklog, writes its own ticket events, and reports the
  structured conclusion to the AM (the direct front role). The AM does not
  relay.
- **`relay`** (a single-agent host with one Q&A surface): the front role is PM.
  PM presents its own round directly (`proxy: false`) and presents a non-front
  role's prepared round verbatim (`presented_by: pm`, `proxy: true`); PM
  records the raw answer and returns it to the role. PM may not rewrite,
  reorder, or add options.
- **Fallback.** When the owner cannot present, the front role presents verbatim
  and the ticket records `presented_by: <front-role id>` and `proxy: true`;
  never silent.
- **Budget.** The role asks within the item's attention budget and an active
  slot; the front role reserves/releases slots and resolves conflicts.
- Files are the truth: the owning role writes the Q&A to the note/worklog; the
  front role reads files, not another agent's chat.

## Triggers, threads, and channels

- Every external event enters through `python scripts/osp_trigger.py ingest`
  and is appended to `.osp/triggers.jsonl`. The trigger script never edits
  source files, the inbox, or the board.
- A **thread** is the event stream for one work item or one external thread
  (PR, IM topic, CI run). The record carries `thread`; a worker is subscribed
  to its work item's thread. Parallel workers on the same thread see the same
  events; they do not talk point-to-point.
- A **channel** is an adapter (Trae chat, IM, GitHub, CI, scheduler). It
  supplies `source` and `channel`; the front role is the router for external
  events and intake. In `direct` mode the owning role also owns its domain
  question channel; a worker never talks to an external channel it does not
  own.
- **Fast path**: `osp_trigger.py` checks source, duplicate external id, item
  state, and human-required, then routes `worker | am | ticket | drop`. The
  front role drains `route=am|ticket` at SessionStart, dispatch, and
  checkpoints.
- **Full-duplex**: an instruction that arrives while a worker runs is ingested
  as `kind=instruction` and queued on the thread; the front role acknowledges
  it and the running worker is not killed. The worker picks it up at its next
  checkpoint, or the front role sends a bounded message. An instruction that
  changes scope or acceptance is re-triaged as a ticket, not appended.
- The front role includes the latest thread events in the worker brief; the
  brief stays bounded.

## Merge and accept

- Preconditions: the PR first pass is approved or its decision ticket is
  resolved; the candidate is refreshed onto the current integration head and its
  verification re-ran after the refresh; the ticket records `base:<sha>`; no
  open Blocker/High; green tests; Spec evidence; the merge gate passes; the
  merge+accept ticket is approved; a T-large Bug's mainline baseline `verify`
  is green.
- Order: review gate -> merge+accept ticket -> merge -> writeback -> close.
- The front role's first pass covers scope, files, evidence, conflicts, and
  tests. It decides "ready for the client", not a deep code review.
- One merge+accept ticket; the client approves both in one checkpoint; the
  front role merges the parent branch; writeback and close follow.
- T-small may batch framing into the same checkpoint. T-medium/T-large keep
  framing separate.
- A Bug shares merge and acceptance in one ticket at every tier; T-small Bugs
  may batch framing, merge, and acceptance in one checkpoint.
- A refactor shares merge and acceptance in one ticket at every tier; T-small
  batches the target into the same checkpoint.
- Never auto-merge; silence blocks.

## Writeback and close

- Decisions -> ADR; conventions/architecture -> SAD views; a change-level
  technical requirement -> change TRD; structure -> `/osp-init`.
- Rebuild/check the docs index; append the worklog; refresh the digest when the
  structure changed; run `python scripts/osp_sad_check.py` only when the SAD
  version pair moves.
- Close only after merge + acceptance + writeback, with no open High/Medium.
- The front role moves the row to `done` only after the gate passes; never
  hand-edit the board.

## Size history and route switching

- Re-grade only at: intake, after product definition, after architecture design,
  at child decomposition.
- Any role may raise a size signal; the front role re-grades with
  `../osp-triage/triage.md` and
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
  rebuilt + client integrated acceptance + writeback.
- The front role moves the row to `done` only after the gate passes; never
  hand-edit the board.

## Decision workflows (Architecture / Algorithm)

All seven types have a route file. Architecture and Algorithm are decision
workflows: their routes are
`skills/osp-architecture/routes/architecture-decision.md` and
`skills/osp-algorithm/routes/algorithm-decision.md`. They have no execute/review
code segment and no merge; the client decision is the acceptance. Their stages
are owned by those route files, not by a generic fallback.
