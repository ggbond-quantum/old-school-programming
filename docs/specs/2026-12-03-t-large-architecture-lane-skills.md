---
id: spec-2026-12-03-t-large-architecture-lane-skills
type: spec
work_item: K60
status: satisfied
supersedes: null
owner: architect
created: 2026-12-03
---

# Spec: T-large architecture lane — phase skill contracts

- Date: 2026-12-03
- Status: satisfied (implemented 2026-12-05)
- traces_to: ADR [T-large architecture lane — phase skill contracts](../adr/2026-12-03-t-large-architecture-lane-skills.md); SAD [06 Runtime view](../sad/06_runtime_view.md); SAD [09 Architecture decisions](../sad/09_architecture_decisions.md); ADR [SAD as the top-level architecture document](../adr/2026-12-04-sad-as-top-level-architecture.md); Feature route ADR [2026-12-02](../adr/2026-12-02-feature-route-structure.md); Bug route ADR [2026-12-03](../adr/2026-12-03-bug-route-structure.md)
- Tech refs: `skills/osp-feature/routes/feature-architecture.md`, `skills/osp-bug/routes/bug-architecture.md`, `skills/osp-workflow/protocol.md`, `skills/osp-build/SKILL.md`, `skills/osp-implement-spec/SKILL.md`, `templates/bug-spec.md`, `templates/trd-change.md`, `templates/adr.md`, `docs/sad/index.md`, `skills/osp-workflow/teaching.md`, `docs/trd/2026-12-05-t-large-architecture-lane-skills.md`, `docs/README.md`

## Background

The two T-large architecture lanes define the sequence, artifacts, gates, and
human decisions, but seven stages still rely on route prose: full-repo scan,
targeted impact analysis, mainline baseline, design-document review,
parent-to-child decomposition, propagation, and integrated acceptance. Bug
framing is also prose plus a template. This Spec fixes the missing skill
contracts so every stage has one owner, a concrete procedure, an artifact, a
gate, and a degradation path. It does not change the type workflows, the menu,
or the human touch budget.

The document system changed after this Spec was approved: the SAD at `docs/sad/`
is now the current architecture truth, the project-level TRD 01–07 is archived,
and a TRD is a per-change technical requirement at
`docs/trd/<date>-<change>.md`
([ADR 2026-12-04](../adr/2026-12-04-sad-as-top-level-architecture.md)). This Spec
uses that hierarchy: the architecture stage writes a change-level TRD and
ADR(s), the architect updates the SAD views and decision log at write-back, and
the document review checks SAD-decision consistency.

## Goals and non-goals

**Goals**

- Give every T-large Feature and Bug stage an explicit owning skill and contract.
- Make the scan, baseline, design review, decomposition, propagation, and
  integrated acceptance reproducible and evidence-bearing.
- Keep one parent branch, sequential child commits, one merge, and zero new
  client touches.
- Align the lane's architecture artifacts with the SAD, ADR, and change-level
  TRD hierarchy.
- Leave a reusable seam for the future software-refactoring work item.

**Non-goals**

- Software refactoring design (the second problem).
- Plugin rebuild (deferred until parallel workflow sessions land).
- New user menus, server, database, console, terminal CLI, worktree, or PR path.
- Changes to `osp-code-review`, `osp-merge`, `osp-triage`, or the attention
  protocol.
- External repository analysers or network calls.
- A SAD version bump or release; the SAD check runs only when the version pair
  moves.

## Stage-to-skill matrix

### Feature T-large

| # | Stage | Owner skill | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | `osp-triage` + `osp-workflow` | `K<n>` with size/route | intake | No |
| 2 | problem definition | `osp-problem-definition` | PRD + parent Spec | framing | Yes, grill rounds |
| 3 | full-repo scan | `osp-architecture-scan` mode `full` | `.osp/context/scans/K<n>-architecture-scan.md` + receipt | scan | No |
| 4 | UX contract | `osp-ux` | PRD `user-flows.md` / `features.md` | commit | No |
| 5 | domain model | `osp-domain-modeling` | `docs/CONTEXT.md` + SAD/change-TRD delta | commit | No |
| 6 | codebase design | `osp-codebase-design` | change-TRD module/seam delta + SAD view proposal | commit | No |
| 7 | architecture design | `osp-architecture-design` | change-level TRD + ADR(s) with plain-language summary + SAD view deltas | commit | No |
| 8 | prototype (conditional) | `osp-prototype` | throwaway branch + recorded decision | decision captured | No |
| 9 | design review | `osp-doc-review` | `## Document review` (SAD/ADR/change TRD consistency) in the parent Spec | design review | No |
| 10 | decision | attention ticket + client | accepted ADR(s) | decision | Yes |
| 11 | decomposition | `osp-decompose` | child Ks + child Spec skeletons + parent child index | decomposition | No |
| 12 | child delivery | `feature-agile.md` + `osp-build` / `osp-implement-spec` parent-branch mode | child commits on the parent branch | per child | Child acceptance, batchable |
| 13 | propagation | `osp-propagate` | updated change TRD/SAD views + decision log/ADR links/CONTEXT/README/module map/docs index | propagation | No |
| 14 | post-propagation review | `osp-doc-review` | second `## Document review` verdict | design review | No |
| 15 | integrated acceptance | `osp-integrated-acceptance` + `osp-merge` | `## Integrated acceptance` + merge+accept ticket (SAD/change TRD current) | integrated acceptance + merge | Yes, once |
| 16 | writeback + close | AM / reviewer | done gate | done | No |

### Bug T-large

| # | Stage | Owner skill | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | `osp-triage` | `K<n>` with severity/size/route | intake | P0 notification |
| 2 | framing + parent Spec | `osp-bug-framing` | parent Bug Spec from `templates/bug-spec.md` | framing | Yes, once |
| 3 | impact analysis | `osp-architecture-scan` mode `impact` | `.osp/context/scans/K<n>-impact.md` + receipt | impact | No |
| 4 | mainline baseline | `osp-baseline` mode `record` | `## Mainline baseline` in the parent Spec | baseline | P0 containment only |
| 5 | full-repo scan | `osp-architecture-scan` mode `full` | `.osp/context/scans/K<n>-architecture-scan.md` + receipt | scan | No |
| 6 | architecture design | `osp-domain-modeling` / `osp-codebase-design` / `osp-architecture-design` / `osp-prototype` | change-TRD deltas + ADR(s) + SAD view deltas | commit | No |
| 7 | design review | `osp-doc-review` | `## Document review` (SAD/ADR/change TRD consistency) in the parent Spec | design review | No |
| 8 | decision | attention ticket + client | accepted ADR(s) | decision | Yes |
| 9 | decomposition | `osp-decompose` | child Bug Ks + child Spec skeletons + parent child index | decomposition | No |
| 10 | child delivery | `bug-agile.md` + `osp-tdd` / `osp-build` / `osp-implement-spec` parent-branch mode | child commits on the parent branch; baseline green after each child | per child | Child acceptance, batchable |
| 11 | propagation | `osp-propagate` | updated change TRD/SAD views + decision log/ADR links/CONTEXT/README/module map/docs index | propagation | No |
| 12 | post-propagation review | `osp-doc-review` | second `## Document review` verdict | design review | No |
| 13 | integrated acceptance | `osp-integrated-acceptance` + `osp-merge`; `osp-baseline` mode `verify` | `## Integrated acceptance` + merge+accept ticket (SAD/change TRD current) | integrated acceptance + merge | Yes, once |
| 14 | writeback + close | AM / reviewer | done gate | done | No |

## Shared contracts

### Artifact paths

- Full scan: `.osp/context/scans/K<n>-architecture-scan.md`.
- Impact analysis: `.osp/context/scans/K<n>-impact.md`.
- Both scan artifacts end with `## Receipt`.
- Change-level TRD: `docs/trd/<date>-<change>.md` from `templates/trd-change.md`;
  one file per change.
- SAD view updates: `docs/sad/` views and `docs/sad/09_architecture_decisions.md`
  at write-back; the SAD is not a `primary_doc`.
- ADR: `docs/adr/<date>-<title>.md` with the mandatory
  `## Plain-language summary` (≤150 words).
- Mainline baseline: a `## Mainline baseline` section in the parent Bug Spec.
- Document review: a `## Document review` section in the parent Spec; findings
  stay there and link to the document locations instead of duplicating them.
- Decomposition: child K rows in `.osp/kanban.md` with `parent`; child Spec
  skeletons under `docs/specs/`; a `## Child index` section in the parent Spec.
- Propagation: a `## Propagation` section in the parent Spec, the updated
  change TRD, SAD views/decision log, documents, and rebuilt docs index.
- Integrated acceptance: an `## Integrated acceptance` section in the parent
  Spec, one merge+accept ticket, and the SAD/change-TRD check.

### Receipt schema

Every scan artifact ends with:

```markdown
## Receipt

- commit: <HEAD sha>
- generated: <ISO-8601 timestamp>
- mode: full | impact
- scope: <paths and directories scanned>
- skipped: <path — reason> (or "none")
- method: subagent | main-agent-read-only
- subagent: <id or none>
- token_cost: <approximate number or unknown>
- freshness: <HEAD sha at write time>
- evidence_count: <number of file:line assertions>
```

The receipt is honest: a skipped path is recorded, a dynamic import or a
subprocess call is not turned into a static edge, and an unknown is written as
`unknown`. The architect verifies the artifact before the scan gate passes.

### Gates and human touches

The gate sequence is:

```
scan -> design review -> client decision -> decomposition -> child delivery
     -> propagation -> post-propagation design review -> integrated acceptance
     -> merge -> writeback -> close
```

For a Bug, impact analysis and the baseline record run before the full scan.

- **Scan gate**: the artifact exists, every architectural assertion has
  `file:line`, skipped items are recorded, and the receipt matches HEAD. A
  load-bearing `unknown` blocks design.
- **Design review gate**: `osp-doc-review` ran all lenses or recorded a failed
  lens; no open Blocker/High; every Medium is fixed or deferred with an owner;
  the SAD agrees with the latest accepted decision and every ADR has the
  mandatory plain-language summary.
- **Decision gate**: the client decides the one-way doors with the ADR's
  plain-language summary; the ticket references the summary and does not
  duplicate it; a rejected decision returns to design.
- **Decomposition gate**: every parent criterion and ADR rule is covered or
  explicitly deferred; every child is T-small/T-medium, carries `parent`, and
  has a Spec skeleton (or a `.osp/plan.md` placeholder for T-small); one parent
  branch; no pure refactor child.
- **Child delivery gate**: each child commits sequentially on the parent branch;
  the Bug baseline or the Feature verification stays green after every child; no
  per-child merge.
- **Propagation gate**: living documents, the change-level TRD, the SAD
  views/decision log, and the docs index are current; the stale-reference sweep
  is clean or recorded; a new decision became an ADR.
- **Post-propagation review gate**: `osp-doc-review` reports no open
  Blocker/High.
- **Integrated acceptance gate**: all children are done; every parent criterion
  has evidence; the Bug baseline is green; the SAD/change-TRD updates are
  current; the SAD check passed when the version pair moved; living documents
  are current; no open Blocker/High; the client accepts.
- **Writeback gate**: the change-level TRD, ADR links, SAD views/decision log,
  docs index, and worklog are current; the SAD is a synthesis and never a gate
  item.
- **Merge gate**: `osp-merge` performs the first pass and the merge after the
  client approves the merge+accept ticket.

Human touches are unchanged. Feature T-large remains 3-14; Bug T-large remains
3-4 (3 without P0 containment, 4 with it). `osp-doc-review`, `osp-decompose`,
and `osp-propagate` add zero client touches. `osp-bug-framing` consumes the
existing framing touch; `osp-integrated-acceptance` consumes the existing
acceptance touch.

### Parent-branch mode

`osp-build` and `osp-implement-spec` gain a parent-branch mode:

- A child Spec or plan declares `parent: K<n>`; the skill resolves the parent
  Spec and the parent branch (`feat/K<n>-<slug>` or `fix/K<n>-<slug>`). If the
  parent or branch is missing, stop and ask the AM; do not invent one.
- Every child commit lands on the parent branch in sequence. No child branch, no
  worktree, no per-child merge.
- After each child, run the parent's verification: the Bug baseline `verify`
  for a Bug parent, or the project's documented verification for a Feature
  parent. A child that breaks it is not done.
- Record the child commit range in the child Spec/plan and the parent child
  index. Return the parent to `review`; never set `done`, merge, or push.

## Skill specifications

Every new skill follows the existing OSP shape: front-matter `name` and
`description`; Overview/Purpose; When / When not; Inputs; Procedure; Outputs;
Gates; Failure and stop rules; Done and evidence; Boundaries. No `## Handoff`
section; external routing stays with the role preflight and
`.osp/capabilities.md`. Skill content is English.

### 1. `osp-architecture-scan`

**Purpose.** Produce an evidence-bearing map of the repository for architecture
decisions, or a targeted impact map for a Bug.

**When / When not.** Use for Feature T-large (`full`), Bug T-large (`impact`,
then `full`), or when a design decision needs a repository fact. Do not use for
code review, a quick file lookup, or implementation.

**Inputs.** `K<n>`, the route, the parent Spec, the PRD/SAD/ADRs/change TRDs, the
repository HEAD, and `.osp/context/` digests. For `impact`, the bug framing and
the reported failure path.

**Procedure.**

1. Record the HEAD SHA, the mode, and the intended scope.
2. Dispatch an independent read-only subagent; this is mandatory when the
   capability exists. Give it the scope, the question list, and the output
   contract; do not give it the intended conclusion. Without a subagent, run the
   same scan in the main agent under a read-only discipline and record
   `no subagent capability`.
3. `full` mode: map the repository tree, modules, imports/coupling, data
   pipelines (entry -> transform -> store/output), schemas/config, entry points,
   tests, existing SAD views, the decision log, ADRs, and change TRDs. Record
   friction points: where understanding a concept requires jumping across
   modules, where an interface is nearly as complex as its implementation, where
   a hidden side effect breaks locality, where a seam is crossed, and which
   areas are hard to test. Use git history only as a hotspot signal, never as
   proof.
4. `impact` mode: map the affected modules, the pipelines the failure crosses,
   the blast radius, persisted data or schemas, public contracts that change, and
   the golden paths that become the mainline baseline.
5. The architect verifies every load-bearing claim at `file:line`; the receipt
   records the verification. A dynamic import or a subprocess call is not turned
   into a static edge. Mark skipped paths and unknowns.
6. Write the artifact and the receipt. Key findings are later copied into the
   change TRD, ADR, and SAD views by the architecture skills.

**Outputs.** `.osp/context/scans/K<n>-architecture-scan.md` or
`.osp/context/scans/K<n>-impact.md`, each ending with `## Receipt`.

**Gates.** The scan gate: artifact exists, evidence is `file:line`, skipped items
are recorded, the receipt matches HEAD, and no load-bearing assertion is
unknown. No scan, no architecture design.

**Failure and stop rules.** A subagent failure falls back to the main agent and
records the degradation. A repository that is too large is scanned in bounded
groups with the skipped groups recorded. A dynamic or generated path that cannot
be verified is marked `unknown`, not guessed.

**Done and evidence.** The artifact path, scope, evidence count, skipped list,
receipt, hotspot list, and affected modules.

**Boundaries.** No design decisions, no code changes, no test runs, no invented
edges, no external analyser dependency, no conclusion without evidence.

### 2. `osp-baseline`

**Purpose.** Define and verify the minimal trunk contract for a T-large Bug.

**When / When not.** Use for Bug T-large (`record` after impact analysis and
before the full scan; `verify` after every child and at integrated acceptance).
Do not use for a Feature, a T-small/T-medium Bug, or a broad test-suite redesign.

**Inputs.** The parent Bug Spec, the impact scan's golden paths, README,
manifests, CI config, and the board row.

**Procedure.**

1. Discover the build, test, and critical entry-point commands from the
   documented sources; do not invent commands.
2. Identify the critical entry-point smoke checks and the core data-pipeline
   golden path from the impact scan.
3. `record`: write the exact commands, expected results, current observed
   result, commit, and timestamp into `## Mainline baseline` in the parent Spec.
4. Run the baseline once. If it is already red, record the failure and the P0
   containment option; never record a false green.
5. `verify`: run the exact recorded commands, compare the results, and append the
   result with commit and timestamp. A child that breaks the baseline is not
   done.

**Outputs.** `## Mainline baseline` in the parent Bug Spec; verify results in the
parent Spec and the worklog.

**Gates.** The baseline gate: commands and expected results exist and pass before
architecture design. The verify gate: the baseline stays green after every child
and at integrated acceptance. P0 containment is the only exception, and it is
recorded and counted in the budget.

**Failure and stop rules.** A command that cannot be discovered is an open
question for the AM, not a guess. A baseline that cannot pass blocks design
unless the P0 containment exception applies. A flaky check is recorded as flaky
with its observed run count; it is not silently dropped.

**Done and evidence.** The command table, expected/observed results, commit,
timestamp, and pass/fail for every run.

**Boundaries.** No new test framework, no product behavior change, no broad
refactor, no false green.

### 3. `osp-doc-review`

**Purpose.** Review every durable document for inconsistency, self-contradiction,
document-code conflict, stale references, and coverage gaps.

**When / When not.** Run before the architecture decision and again after
propagation. Also run on client request. Do not use for code review
(`osp-code-review`), security audit, or document editing.

**Inputs.** The parent Spec, SAD, ADR, change-level TRD, PRD, UX
`user-flows.md` / `features.md`, Plan, Algorithm Note, `docs/CONTEXT.md`, both
READMEs, docs index, scan artifacts, and the repository at HEAD. Gitignored
`docs/research/` and `docs/intent/` notes are process inputs, not review
targets.

**Procedure.**

1. Build a document inventory: path, type, status, owner, last commit.
2. Run five lenses:
   - **Cross-document consistency** — the same term, decision, ID, status, or
     contract has one meaning across PRD, change TRD, ADR, Spec, UX, CONTEXT,
     Plan, Algorithm Note, README, docs index, and SAD; the SAD agrees with the
     latest accepted ADR/decision log (the latest decision wins; a SAD edit
     alone is not a decision).
   - **Internal contradiction** — a document contradicts itself, duplicates a
     decision, leaves an unresolved `[ASSUMPTION]`, has stale front-matter, has
     an ADR without the mandatory plain-language summary, or has a change TRD
     without SAD/ADR/Spec links.
   - **Document-code conflict** — sample every architectural assertion and
     verify it at `file:line`; report a mismatch with both locations.
   - **Stale references** — broken links, retired paths, superseded ADR IDs,
     change-TRD links, SAD decision-log entries, and docs-index events that no
     longer match the documents.
   - **Coverage** — every parent criterion, ADR rule, SAD view requirement, NFR
     dimension, and structural dimension is decided, deferred with an owner, or
     open.
3. Normalize findings: `id`, `lens`, `doc:line`, `conflict_with`,
   `trigger_condition`, `consequence`, `severity`, `proposed_resolution`.
4. Triage with the existing severity scale and route each finding to
   `decision_needed`, `patch`, or `defer`. The reviewer does not edit the
   documents; findings go to the producing role, then are re-checked.
5. Write `## Document review` in the parent Spec and the reviewer worklog. The
   section stays in the parent Spec; link to the document locations instead of
   duplicating them.

**Outputs.** `## Document review` in the parent Spec and the reviewer worklog;
no separate report.

**Gates.** The design review gate: all lenses ran or a failed lens is recorded;
no open Blocker/High; every Medium is fixed or deferred with an owner; the SAD
agrees with the latest accepted decision and every ADR has the mandatory
plain-language summary.

**Failure and stop rules.** A missing document is an open question for the
producing role. A failed lens is recorded, and the review is reported as
incomplete rather than clean. A doc-code mismatch that cannot be verified is
marked `maybe-false` with what would settle it.

**Done and evidence.** The inventory, lenses run/failed, findings with verdicts,
re-check result, SAD/decision-log consistency, the ADR summary check, and the
final no-open-Blocker/High statement.

**Boundaries.** No code review, no document edits, no invented severity, no
claim without a location.

### 4. `osp-bug-framing`

**Purpose.** Turn a reported defect into a confirmed Bug framing and a parent Bug
Spec.

**When / When not.** Use for Bug T-medium and T-large. T-small uses the
compressed route and `.osp/plan.md`. Do not use for a new capability
(`osp-feature`), a hypothesis (`osp-experiment`), or a standalone architecture
decision.

**Inputs.** `K<n>`, the report verbatim, severity, PRD/SAD/change TRD/Spec/
contract, read-only access to the affected code, and `templates/bug-spec.md`.

**Procedure.**

1. Capture the observed behavior, expected behavior, expectation source
   (PRD/SAD/change TRD/Spec/contract/client confirmation), affected modules,
   acceptance (observed behavior gone and regression retained), and severity
   P0/P1/P2.
2. Identify the deviation source and whether the expectation is contested or
   ambiguous. If contested, invoke `osp-problem-definition` for a bounded
   exploration before writing.
3. Write the parent Bug Spec from the template. Fill Observed vs Expected,
   Impact, Acceptance, Severity, and Expectation source. Leave Reproduction,
   Root cause, Fix scope, and Regression to RED/GREEN.
4. Confirm with the client once; at most one clarification round. Record open
   questions and the size history.
5. Hand off to impact analysis for T-large or RED for T-medium.

**Outputs.** `docs/specs/<date>-<slug>.md` from `templates/bug-spec.md` with the
parent fields; front-matter `parent` for a child; framing record in the worklog.

**Gates.** The framing gate: all six items are complete, the expectation source
is cited, severity is set, and the client confirms once. No reproduction is
required at this gate.

**Failure and stop rules.** A missing expectation source is an open question,
not a Bug. A new capability is a Feature child. A non-deterministic signature is
not rejected here; it is recorded for the Experiment child rule.

**Done and evidence.** The parent Spec path, six items, expectation source,
severity, client confirmation, and open questions.

**Boundaries.** No RED, no fix, no new behavior, no architecture decision, no
scope expansion.

### 5. `osp-decompose`

**Purpose.** Turn an accepted architecture decision and parent Spec into child
work items with Spec skeletons, dependency order, and parent links.

**When / When not.** Use after the client decision and before child delivery for
Feature T-large and Bug T-large. Do not use for PRD-to-epic planning
(`osp-create-epics-and-stories`) or for a single child that is already small.

**Inputs.** The parent Spec, accepted ADR/change TRD/SAD views,
PRD/UX/CONTEXT, scan artifacts, and the current board.

**Procedure.**

1. Build a requirement and decision inventory: every parent acceptance
   criterion, ADR invariant, SAD view requirement, NFR rule, and deferred item
   that needs work.
2. Slice vertically: one child is one user-value outcome or one defect
   containment slice, end-to-end verifiable in one session. Do not slice by
   layer or theme. Do not create a standalone setup, go-live, or pure refactor
   child.
3. Enforce the child size cap: T-small or T-medium only. A child that needs
   T-large means the decomposition failed; return to architecture design and
   split again.
4. For each child, write the title, type (Feature or Bug), size,
   `parent: K<n>`, `covers` (parent criterion, ADR, or SAD view IDs), `verify`
   (observable evidence), dependencies (`blocked_by`/`after`), the parent
   branch, and an acceptance theme.
5. Write a child Spec skeleton for each T-medium child: goal, traces, `parent`,
   `covers`, `verify`, acceptance themes, dependencies, parent branch, and size.
   For a T-small child, create the board row and a `.osp/plan.md` placeholder;
   do not write a full executable Spec.
6. Run the coverage check: every parent criterion, ADR rule, and SAD view
   requirement is covered by a child or explicitly deferred with an owner. No
   orphan child.
7. Order by dependency, then risk, then value. Update the parent `## Child
   index` and the board `parent` column. Keep one parent branch.
8. Present the coverage matrix and the order to the AM. The client decision
   already happened; decomposition adds no client touch.

**Outputs.** Child K rows, child Spec skeletons, parent `## Child index`, board
`parent` links, and the coverage matrix.

**Gates.** The decomposition gate: coverage complete, every child is
T-small/T-medium, every child has `parent`, one parent branch, and no pure
refactor child.

**Failure and stop rules.** A T-large child returns to design. A missing parent
criterion is an open question for the architect. A child with no observable
outcome is split or merged.

**Done and evidence.** The coverage matrix, child list with Spec paths, board
diff, parent index, and open gaps.

**Boundaries.** No implementation, no new architecture decision, no full child
Specs, no per-child branch, no pure refactor child.

### 6. `osp-propagate`

**Purpose.** Update living documents and indexes after child delivery or a
decision so the repository remains consistent.

**When / When not.** Use after children are delivered and before integrated
acceptance; also after a decision that changes durable documents. Do not use for
a one-off typo fix or a document review (use `osp-doc-review`).

**Inputs.** The parent Spec, SAD, ADR, change-level TRD, docs index, module map,
README, `docs/CONTEXT.md`, child Specs, and child commits.

**Procedure.**

1. Inventory the changed decisions, behavior, and structure from the child
   commits and Specs.
2. Update the change-level TRD (`docs/trd/<date>-<change>.md`,
   `templates/trd-change.md`) and its links to the SAD/ADR/Spec. A new decision
   becomes a new ADR; never rewrite a decided ADR in place.
3. Update `docs/CONTEXT.md` terms; update the PRD/UX only when behavior changed.
4. Update the README and `docs/README.md` sections; refresh the module map with
   `/osp-init` (or `python scripts/osp_init.py`) when the structure changed.
5. Update the affected SAD views and `docs/sad/09_architecture_decisions.md`.
   The SAD is a synthesis: a new decision becomes an ADR first. If the SAD
   version pair moved, run `python scripts/osp_sad_check.py`; otherwise record
   "no version change".
6. Rebuild and check `.osp/docs/index.jsonl` with
   `python scripts/osp_docs_index.py rebuild` and `check`; the index is derived
   from document front-matter.
7. Run the stale-reference sweep: broken links, retired paths, old IDs, and
   duplicate decisions.
8. Record `## Propagation` in the parent Spec and the worklog. Hand the result
   to `osp-doc-review` for the post-propagation check.

**Outputs.** Updated change TRD, SAD views/decision log, durable documents, docs
index, module map, and a `## Propagation` section.

**Gates.** The propagation gate: changed documents are committed, the
change-level TRD and SAD views/decision log are current, the SAD check passed
when the version pair moved, the docs index is rebuilt, the stale-reference
sweep is clean or recorded, and one writer per file holds.

**Failure and stop rules.** A new decision is an ADR, not a silent change-TRD or
SAD edit. A missing document is created through `osp-doc` only when the document
type is required; otherwise it is an open question. A structure change that
cannot be refreshed is recorded as skipped with the reason.

**Done and evidence.** The document diff, change-TRD diff, SAD view/decision-log
diff, docs-index output, stale-reference sweep, module-map refresh, and worklog.

**Boundaries.** No new decisions disguised as propagation, no source changes, no
ADR rewrites, no per-feature copies.

### 7. `osp-integrated-acceptance`

**Purpose.** Prove that the integrated parent result meets the parent criteria
and the mainline baseline before merge and close.

**When / When not.** Use when all children are done, after propagation and the
post-propagation document review, and before merge/accept. Do not use for a
child-level acceptance, a code review, or the merge itself.

**Inputs.** The parent Spec, SAD, change-level TRD, child Specs/plans, child
commits, the baseline, the document review, and the merge gate.

**Procedure.**

1. Verify every child is done and the parent branch is coherent.
2. Build the integration evidence table: each parent criterion, the child and
   commit that covers it, the command or observation, and the result.
3. Run the project's full verification suite. For a Bug parent, call
   `osp-baseline` mode `verify` and record the exact output.
4. Check that the change-level TRD exists and links the SAD/ADR/Spec, that the
   affected SAD views and decision log are current, that living documents and the
   docs index are current, and that the post-propagation `osp-doc-review` has no
   open Blocker/High. Run `python scripts/osp_sad_check.py` when the version
   pair moved.
5. Check that `osp-code-review` has no open Blocker/High and that the parent diff
   contains only the intended child work and writeback.
6. Prepare the merge+accept ticket: summary, evidence, merge danger (door and
   blast radius), Spec/ADR links, commit list, review verdicts, and residual
   risks.
7. The client accepts in one checkpoint. `osp-merge` performs the merge; the AM
   closes the parent.

**Outputs.** `## Integrated acceptance` in the parent Spec, the evidence table,
the change-TRD/SAD check, the merge+accept ticket, and the acceptance record.

**Gates.** The integrated acceptance gate: all children done, every parent
criterion evidenced, the Bug baseline green, the change TRD/SAD views/decision
log current, the SAD check passed when the version pair moved, documents
current, no open Blocker/High, and the client accepts. The merge gate remains
separate.

**Failure and stop rules.** A missing child or criterion blocks acceptance. A red
baseline blocks acceptance unless the P0 containment exception applies. A
missing change-TRD or SAD update blocks acceptance for an architecture-relevant
change. A failed document review returns to propagation. A rejected acceptance
returns to the failing child or design; no merge.

**Done and evidence.** The evidence table, command outputs, document review
verdict, change-TRD/SAD check, merge+accept ticket, client decision, and merge
commit.

**Boundaries.** No code changes, no merge, no acceptance on unverified claims,
no skipped document review.

## Route, protocol, and documentation changes

The stage numbers below refer to the current route files at 2026-12-03. Re-read
both routes before editing; parallel workflow sessions may have shifted a row.

### `skills/osp-feature/routes/feature-architecture.md`

- Stage 3: replace the prose with `osp-architecture-scan` mode `full` and the
  per-K path `.osp/context/scans/K<n>-architecture-scan.md`.
- Stages 5-7: the domain, codebase, and architecture skills write a change-level
  TRD (`templates/trd-change.md`), ADR(s) with the mandatory plain-language
  summary, and SAD view deltas; the old project-level TRD directory is not
  used.
- Stage 9: replace the review prose with `osp-doc-review` (pre-decision).
- Stage 11: replace the decomposition prose with `osp-decompose`.
- Stage 13: replace the propagation prose with `osp-propagate`; it updates the
  change-level TRD, the SAD views/decision log, and the docs index.
- Insert a post-propagation `osp-doc-review` stage before integrated acceptance.
- Stage 15: replace the acceptance prose with `osp-integrated-acceptance`; it
  checks the change TRD/SAD updates; the merge remains `osp-merge`.
- Delete the external-analyser sentence from the scan gate.
- Update the AM checklist with the scan receipt, design review verdict,
  decomposition coverage, propagation, post-propagation review, SAD/change-TRD
  check, and integrated acceptance evidence.

### `skills/osp-bug/routes/bug-architecture.md`

- Stage 2: use `osp-bug-framing` for the six items and the parent Bug Spec.
- Stage 3: replace the impact prose with `osp-architecture-scan` mode `impact`.
- Stage 4: replace the baseline prose with `osp-baseline` mode `record`.
- Stage 5: replace the scan prose with `osp-architecture-scan` mode `full`.
- Stage 6: the architecture skills write a change-level TRD
  (`templates/trd-change.md`), ADR(s) with the plain-language summary, and SAD
  view deltas; the old project-level TRD directory is not used.
- Stage 7: replace the review prose with `osp-doc-review` (pre-decision).
- Stage 9: replace the decomposition prose with `osp-decompose`.
- Stage 11: replace the propagation prose with `osp-propagate`; it updates the
  change-level TRD, the SAD views/decision log, and the docs index.
- Insert a post-propagation `osp-doc-review` stage before integrated acceptance.
- Stage 13: replace the acceptance prose with `osp-integrated-acceptance` and
  `osp-baseline` mode `verify`; it checks the change TRD/SAD updates; the merge
  remains `osp-merge`.
- Delete the external-analyser sentence from the scan gate.
- Update the AM checklist with the framing Spec, impact receipt, baseline
  record, scan receipt, design review verdict, decomposition coverage,
  propagation, post-propagation review, baseline verify, SAD/change-TRD check,
  and integrated acceptance evidence.

### `skills/osp-workflow/protocol.md`

- Add the document review to the review matrix for both Feature and Bug
  T-large: before the decision and after propagation; never skipped.
- Add the parent-branch mode to the branch model: child commits sequential on
  the parent branch; no per-child branch or merge; each child runs the parent's
  verification.
- Add the Bug baseline `record`/`verify` to the Bug acceptance row.
- Add the SAD contract: the SAD is not a `primary_doc`; an architecture-relevant
  T-large change updates the SAD views and decision log and adds a change-level
  TRD at write-back; the ADR plain-language summary precedes the decision
  ticket; the docs index is rebuilt and checked.
- Add a `## T-large architecture lane gates` subsection listing scan, design
  review, decision, decomposition, child delivery, propagation,
  post-propagation review, integrated acceptance, and merge, with the
  `never skipped` rule for document review.
- Keep the human touch budgets and the merge/accept sequence unchanged.

### `skills/osp-feature/routes/feature-agile.md` and `skills/osp-bug/routes/bug-agile.md`

- Add a child-delivery note: when a child Spec or plan carries `parent: K<n>`,
  delivery runs on the parent branch, uses the parent verification (Bug
  baseline `verify` or the Feature project suite), and does not create a
  per-child merge.

### Entry skills, docs, and tests

- `skills/osp-feature/SKILL.md`: update the T-large route summary with the new
  skills and the post-propagation review.
- `skills/osp-bug/SKILL.md`: update the T-large route summary with the framing,
  impact, baseline, scan, review, decomposition, propagation, and acceptance
  skills.
- `skills/osp-build/SKILL.md` and `skills/osp-implement-spec/SKILL.md`: add the
  parent-branch mode, including resolution, sequential commits, verification,
  and the no-merge/no-`done` rule.
- `skills/osp-architecture-design/SKILL.md`, `skills/osp-codebase-design/SKILL.md`,
  and `skills/osp-domain-modeling/SKILL.md`: align the procedure headings and
  inputs with `templates/trd-change.md` and `docs/sad/`; remove the stale
  `architecture.md` / `conventions.md` output wording.
- `docs/README.md`: add the seven skills to the skills section and update the
  T-large description with the SAD/change-TRD hierarchy, the per-K scan path,
  document review, decomposition, propagation, baseline, and integrated
  acceptance.
- `skills/osp-help/SKILL.md`: update the workflow help text; no new menu item.
- Tests: extend `tests/test_osp_routing.py` and `tests/test_osp_bug_route.py` for
  the new stage-to-skill mapping, per-K paths, and SAD/change-TRD references;
  add a `tests/test_osp_architecture_lane.py` for the seven skill contracts,
  receipt schema, parent-branch mode, and route references. Update the docs-index
  test for the new documents.

## Failure and degradation

| Condition | Response |
|---|---|
| No subagent available | Main agent scans read-only; record `no subagent capability`; the scan gate still requires evidence. |
| A load-bearing scan assertion is unknown | Mark `unknown`, block architecture design, and ask for the missing evidence. |
| `osp-doc-review` finds a Blocker/High | Return to the architect; delay the client decision until resolved and re-checked. |
| The baseline is red before design | Record the failure; P0 containment is allowed, otherwise block design until green or an explicit client decision. |
| A child grows to T-large | Decomposition failed; return to design and split again. |
| A child breaks the baseline | The child is not done; fix it before the next child. |
| Propagation discovers a new decision | Write an ADR; never silently change the change TRD or SAD. |
| The SAD disagrees with the latest accepted ADR | The ADR wins; correct the SAD views/decision log during propagation; never edit a decided ADR. |
| An architecture-relevant change has no SAD update or change TRD | Block integrated acceptance; update the change TRD and SAD views/decision log. |
| Integrated acceptance fails | No merge and no acceptance; return to the failing child or design. |
| The client is silent at a gate | The stage stays blocked; never auto-approve. |
| The scan subagent fails | Fall back to the read-only main agent and record the degradation; do not skip the gate. |

## Implementation plan and test expectations

The implementation plan (produced after this Spec is approved) will:

1. Add the seven skill directories and `SKILL.md` files.
2. Extend `osp-build` and `osp-implement-spec` with the parent-branch mode.
3. Update the two route files, the shared protocol, the two entry skills,
   `docs/README.md`, and `osp-help`.
4. Align the architecture skills' output headings and inputs with
   `templates/trd-change.md` and `docs/sad/`.
5. Add or update tests for the stage-to-skill mapping, per-K paths, receipt
   schema, document review section, decomposition coverage, baseline
   record/verify, propagation, SAD/change-TRD checks, integrated acceptance, and
   parent-branch mode.
6. Run the full test suite (`uv run pytest` and the project's documented
   commands) and record the evidence.
7. Run a tabletop walkthrough of both lanes with a synthetic `K<n>`, including
   the change-TRD/SAD propagation path; the walkthrough is the pilot for the new
   contracts. No real T-large pilot is required before the implementation
   closes.
8. Update the affected SAD views (05, 06, 09) and the decision log at write-back;
   keep the SAD at 0.3.1 unless a release and run `osp_sad_check.py` only when
   the version pair moves.
9. Rebuild the plugin only after the parallel workflow sessions land.

## Tabletop walkthrough (2026-12-05)

Synthetic parent `K900` (Feature T-large) and `K901` (Bug T-large) were walked
through both lane contracts:

- Feature: problem definition -> `osp-architecture-scan` full -> UX/domain/
  codebase/architecture -> `osp-doc-review` -> client decision ->
  `osp-decompose` -> child delivery in parent-branch mode ->
  `osp-propagate` -> `osp-doc-review` -> `osp-integrated-acceptance` ->
  `osp-merge`.
- Bug: `osp-bug-framing` -> `osp-architecture-scan` impact -> `osp-baseline`
  record -> full scan -> architecture -> `osp-doc-review` -> decision ->
  `osp-decompose` -> child delivery with baseline `verify` ->
  `osp-propagate` -> `osp-doc-review` -> `osp-integrated-acceptance` ->
  `osp-merge`.

The walkthrough confirmed that every stage names an owner skill, every artifact
has a path and a gate, the parent branch stays single, the client touches stay
at the existing points, and the SAD/change-TRD write-back is explicit. It is a
desk-check, not a real T-large pilot.

## Evidence (2026-12-05)

- `.venv/Scripts/python -m pytest -q` -> `189 passed`.
- `python scripts/osp_docs_index.py rebuild` / `check` -> `index: OK (127
  entries)`.
- `python scripts/osp_sad_check.py` -> `sad: OK (14 files, version 0.3.1)`.
- Change-level TRD:
  `docs/trd/2026-12-05-t-large-architecture-lane-skills.md`.
- New skill files: 7; extended delivery skills: 2; routes updated: 4; protocol
  updated: 1; entry/help/docs updated: 7 (two entry skills, help, README, SAD
  05/06/09); tests added/updated: 3.
- The tabletop walkthrough is recorded above.

## Acceptance criteria

- [x] The stage matrix covers every T-large Feature and Bug stage and names the
      owning skill or skill set for every stage.
- [x] Seven skill specifications each contain purpose, when/when not, inputs,
      procedure, outputs, gates, failure rules, done/evidence, and boundaries.
- [x] The scan skill defines `full` and `impact` modes, per-K paths, an
      independent read-only subagent, a read-only degradation, and no external
      analyser dependency.
- [x] The receipt schema records commit, time, mode, scope, skipped items,
      method, subagent, token cost, freshness, and evidence count.
- [x] The baseline skill defines `record` and `verify`, the parent Bug Spec
      section, the P0 containment exception, and the per-child verify rule.
- [x] The document review skill defines five lenses, the finding format, the
      triage/route rules, the pre-decision and post-propagation runs, and the
      no-document-edit rule.
- [x] The decomposition skill enforces vertical slices, T-small/T-medium child
      sizes, `parent`, `covers`/`verify`, one parent branch, and no pure refactor
      child.
- [x] The propagation skill updates the change-level TRD, SAD views/decision
      log, ADR links, CONTEXT, README, module map, and docs index, and runs the
      stale-reference sweep.
- [x] The integrated acceptance skill prepares the evidence table, runs the full
      verification, calls the Bug baseline verify, checks the change-TRD/SAD
      updates, and leaves the merge to `osp-merge`.
- [x] The architecture stage writes a change-level TRD from
      `templates/trd-change.md`, ADR(s) with the mandatory
      `## Plain-language summary`, and SAD view deltas; the archived
      project-level TRD is not referenced.
- [x] `osp-doc-review` checks SAD-vs-latest-decision consistency, the ADR
      plain-language summary, and change-TRD/SAD/ADR links.
- [x] `osp-propagate` updates the SAD views and decision log and runs
      `python scripts/osp_sad_check.py` only when the version pair moves.
- [x] `osp-integrated-acceptance` verifies the SAD/change-TRD updates and the
      SAD check when the version pair moves.
- [x] The ADR contains the mandatory plain-language summary and the amendment
      note for the SAD alignment.
- [x] The design and implementation references point to the SAD and the
      2026-12-04 SAD ADR, not the archived project-level TRD.
- [x] The parent-branch mode is specified for `osp-build` and
      `osp-implement-spec`.
- [x] The failure table covers every condition listed above.
- [x] Human touch budgets are unchanged and no new menu item is added.
- [x] The out-of-scope list names software refactoring, the plugin rebuild, and
      external analysers.

## Write-back check

After all criteria pass, close the loop before declaring done:

- [x] New architectural decision made? → the ADR exists at
      `docs/adr/2026-12-03-t-large-architecture-lane-skills.md` and contains the
      mandatory `## Plain-language summary`.
- [x] Conventions or architecture changed? → update the change-level TRD, the
      SAD views/decision log, and the shared protocol in the implementation
      item; run `python scripts/osp_sad_check.py` only when the version pair
      moves.
- [x] Project structure changed? → refresh the digest with
      `python scripts/osp_init.py`.
- [x] Docs index updated? → run `python scripts/osp_docs_index.py rebuild` and
      `check` after the document commits.
