---
id: spec-2026-12-05-refactor-workflow-design
type: spec
work_item: K66
status: satisfied
supersedes: null
owner: architect
created: 2026-12-05
---

# Spec: Refactor workflow — sixth type, two lanes, behavior-preserving evidence

- Date: 2026-12-05
- Status: satisfied (implemented 2026-12-05)
- traces_to: ADR [Refactor as the sixth OSP workflow](../adr/2026-12-05-refactor-as-sixth-workflow.md); ADR [Five workflow split](../adr/2026-12-03-five-workflow-split.md); ADR [T-large architecture lane](../adr/2026-12-03-t-large-architecture-lane-skills.md); SAD [06 Runtime view](../sad/06_runtime_view.md); SAD [09 Architecture decisions](../sad/09_architecture_decisions.md)
- Tech refs: `skills/osp-refactor/`, `skills/osp-triage/`, `skills/osp-workflow/protocol.md`, `skills/osp-baseline/SKILL.md`, `skills/osp-build/SKILL.md`, `skills/osp-implement-spec/SKILL.md`, `skills/osp-code-review/SKILL.md`, `skills/osp-integrated-acceptance/SKILL.md`, `templates/spec/refactor-spec.md`, `docs/README.md`

## Background

The five-workflow split has no refactoring home. A Bug fix must not absorb
drive-by refactors, a Feature must not pretend a behavior-preserving change is
new product behavior, and `osp-architecture` is a decision-only workflow with
no code. The T-large lane ADR reserved refactoring as a separate work item and
`osp-decompose` rejects pure refactor children.

This Spec adds the sixth type `refactor`: delivery work whose public behavior
must not change while the internal structure reaches a named target. It reuses
the T-large scan, document review, propagation, and integrated-acceptance
machinery, and extends the existing baseline, build, implement-spec, code-review,
and integrated-acceptance skills instead of adding a second execution stack.

## Goals and non-goals

**Goals**

- Give refactoring an explicit type, primary document, two lanes, size rubric,
  human budget, review lens, and acceptance contract.
- Keep Feature/Bug scope clean; a refactor is always a separate work item.
- Prove behavior preservation with a baseline and characterization tests.
- Make large refactors incremental through expand-contract tickets on one
  parent branch.
- Reuse the existing evidence machinery; no new document type.

**Non-goals**

- Behavior-changing redesign, public API/schema/dependency migration, or a
  defect fix. Those are Feature, Architecture, or Bug.
- Child Ks under a refactor parent; one Refactor Spec with tickets is enough.
- A new execution skill, a new review skill, or a new baseline skill.
- A real large-refactor pilot; this Spec uses a tabletop.
- Plugin rebuild; deferred until the parallel workflow sessions land.

## Type and boundary

| Request | Type | Why |
|---|---|---|
| Same public behavior, different internal structure | `refactor` | The acceptance contract is "behavior unchanged, structure goal met". |
| New or changed user-visible behavior | `feature` | The behavior contract changes. |
| A defect with a recorded failure signature | `bug` | Existing behavior is wrong; repro-first. |
| Public API/schema/data/dependency migration | `architecture` + delivery | The contract changes; one-way-door decision first. |
| A decision with no code | `architecture` | No delivery evidence. |
| A hypothesis or measurement | `experiment` | No delivery behavior. |

Feature/Bug cannot contain a drive-by refactor. They may link a standalone
refactor through `blocked_by` (the Feature/Bug waits) or `informed_by` (soft
context). `osp-decompose` keeps its "no pure refactor child" rule for Feature
and Bug parents.

## Size rubric and lanes

### Five signals

| Signal | T-small | T-medium | T-large |
|---|---|---|---|
| Behavior risk | Isolated internal unit | Shared internal path | Public-contract-adjacent or core pipeline |
| Blast radius | <=1 module | 2-3 modules | Crosses module boundaries or the core pipeline |
| Seam/interface change | None | An internal seam with a few callers | A widely used internal seam or a contract-adjacent interface |
| Reversibility | Direct revert | Batch revert | One-way structural deletion or a removed seam |
| Test/characterization gap | Strong suite | Partial coverage or a few gaps | No reliable behavior signal; characterization needed |

Rules: any large signal makes it T-large; otherwise any medium signal makes it
T-medium; otherwise it is T-small. Grade up when in doubt. Re-grade at intake,
after inventory/scan, after target design, and after the first batch.

### Lanes

| Tier | Lane | Ceremony |
|---|---|---|
| T-small | `refactor-agile.md` | Compressed inventory and target; one batched checkpoint. |
| T-medium | `refactor-agile.md` | Targeted scan, target design, two checkpoints. |
| T-large | `refactor-architecture.md` | Full scan, behavior baseline, target design, doc review, target decision, expand-contract tickets, propagation, integrated acceptance. |

### Human budget

| Tier | Target | Merge + accept | Total |
|---|---|---|---|
| T-small | batched with accept | 1 | 1 |
| T-medium | 1 | 1 | 2 |
| T-large | 1 (reversible may batch) | 1 | 2-3 |

The architect leads framing and target design; the r-analyst co-writes the
Refactor Spec and acceptance criteria; the engineer executes and records
evidence; the reviewer owns the evidence gate; the client owns the target and
acceptance.

## Stage tables

### refactor-agile.md (T-small / T-medium)

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | AM | `K<n>`, type `refactor`, size | intake | No |
| 2 | framing + Refactor Spec | architect + r-analyst | eight-section Spec: goal, behavior contract, inventory, target, batch plan, baseline, acceptance, write-back | framing + readiness | T-small batched; T-medium goal |
| 3 | inventory + targeted scan | architect | current structure, callers, coverage, friction points with `file:line` | scan + commit | No |
| 4 | behavior baseline | engineer + architect | `## Behavior baseline` record | baseline | No |
| 5 | target design | architect | target module/seam, deletion test, expand-contract decision | target review | T-medium target checkpoint; T-small batched |
| 6 | execute batches | engineer | `osp-build` or `osp-implement-spec` refactor mode; baseline green after every batch | commit + per batch | No |
| 7 | verify | engineer + reviewer | baseline verify, behavior-contract evidence, structure-goal evidence | verify | No |
| 8 | review | reviewer | `osp-code-review` refactor lens + `## Review` | review | No |
| 9 | merge + accept | AM + client | one merge+accept ticket | merge + accept | T-small 1; T-medium 2 |
| 10 | writeback + close | AM / reviewer | change TRD/SAD/docs index/worklog | done | No |

### refactor-architecture.md (T-large)

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | AM | parent `K<n>`, type `refactor`, T-large | intake | No |
| 2 | framing + parent Spec | architect + r-analyst | eight-section parent Refactor Spec | framing | goal confirmation |
| 3 | full scan | `osp-architecture-scan` mode `full` | `.osp/context/scans/K<n>-architecture-scan.md` + receipt | scan | No |
| 4 | behavior baseline | `osp-baseline` mode `refactor` record | `## Behavior baseline` | baseline | No |
| 5 | target design | `osp-codebase-design` + `osp-architecture-design` | change TRD + ADR draft with plain-language summary + SAD view deltas | target design | No |
| 6 | doc review | `osp-doc-review` | `## Document review` | design review | No |
| 7 | target decision | client | target/one-way ticket; ADR accepted | decision | one-way ticket; reversible may batch |
| 8 | ticket execution | `osp-implement-spec` refactor mode | expand -> migrate -> contract tickets on the parent branch | per ticket | No |
| 9 | per-ticket verify + review | engineer + reviewer | baseline green + refactor lens | per ticket | No |
| 10 | propagation | `osp-propagate` | change TRD/SAD views/decision log/docs index | propagation | No |
| 11 | post-propagation review | `osp-doc-review` | second review verdict | design review | No |
| 12 | integrated acceptance | `osp-integrated-acceptance` refactor mode + `osp-merge` | tickets done, baseline verify, structure goal, merge+accept ticket | integrated acceptance + merge | Yes, 2-3 total |
| 13 | writeback + close | AM / reviewer | done gate | done | No |

The T-large lane does not use `osp-decompose`; the tickets live in the one
Refactor Spec. The parent branch stays single; no child Ks; no per-ticket merge.

## Primary artifacts

### Refactor Spec (type `spec`)

Path: `docs/specs/<yyyy-mm-dd>-refactor-<slug>.md`, from
`templates/spec/refactor-spec.md`. Fixed sections:

1. Goal and non-goals.
2. Behavior contract (public interfaces, persisted formats, CLI/API responses,
   observable side effects, performance only when named).
3. Current inventory (modules, callers, coupling, test coverage, friction
   points, `file:line`).
4. Target structure (module/seam map, deletion test, expected coupling and
   locality).
5. Batch plan (expand / migrate / contract; per-batch verification; rollback).
6. Baseline evidence (before/after; the characterization tests).
7. Acceptance criteria (behavior preserved, structure goal met, no drive-by
   behavior change).
8. Review and write-back.

A Spec missing any section is not ready. A T-large or non-trivial change adds a
change-level TRD; a one-way-door target adds an ADR with the mandatory
plain-language summary.

### Behavior contract and expand-contract

- Public behavior includes public interfaces, persisted data formats, CLI/API
  responses, and observable side effects. Internal call sequences are not
  behavior.
- Tests may move to the new seam, but assertions about public behavior must not
  change. If an assertion must change, the behavior changed: stop and re-triage.
- Performance is checked only when the goal names a budget.
- Expand-contract is mandatory when a seam has more than one caller or a widely
  used internal API. A single-caller local refactor may replace directly.
- Expand: add the new structure while callers still work. Migrate: move callers
  in batches, baseline green after each. Contract: delete the old path, baseline
  green. If a batch cannot keep the baseline green, split it; do not hide it in
  a second integration branch.
- Rollback: revert the batch commits; the old path remains until contract.

## Review and acceptance

- `osp-code-review` adds a refactor lens: behavior preserved (baseline green, no
  public assertion change), structure goal met (deletion test, depth/locality,
  coupling), scope discipline (no behavior change or drive-by fix), and
  rollback.
- `osp-doc-review` checks the Refactor Spec, change TRD, ADR/SAD consistency,
  and the plain-language summary.
- `osp-integrated-acceptance` adds a refactor mode: all tickets done, baseline
  verify, behavior-contract evidence, structure-goal evidence, SAD/change-TRD
  current, one merge+accept ticket.
- The reviewer never signs a behavior change as a refactor; the client accepts
  the structure, not a changed user experience.

## Skill and file changes

| File | Change |
|---|---|
| `skills/osp-refactor/SKILL.md` | New entry: trigger, first step, size route, contract, boundaries. |
| `skills/osp-refactor/routes/refactor-agile.md` | New T-small/T-medium stage table and checklist. |
| `skills/osp-refactor/routes/refactor-architecture.md` | New T-large stage table and checklist. |
| `templates/spec/refactor-spec.md` | New eight-section Spec template. |
| `skills/osp-triage/SKILL.md` | Add type row, budget row, routing, boundary rules. |
| `skills/osp-triage/triage.md` | Add the refactor five-signal rubric and lanes. |
| `skills/osp-baseline/SKILL.md` | Add `refactor` mode: behavior contract, full suite, characterization tests, golden paths. |
| `skills/osp-build/SKILL.md` | Add `refactor` mode: baseline before/after, structure-only diff, no new-behavior RED. |
| `skills/osp-implement-spec/SKILL.md` | Add `refactor` mode for expand-contract tickets on the parent branch. |
| `skills/osp-code-review/SKILL.md` | Add the refactor lens and depth. |
| `skills/osp-integrated-acceptance/SKILL.md` | Add the refactor parent mode (tickets, baseline, structure goal). |
| `skills/osp-doc-review/SKILL.md` | Include Refactor Spec and change TRD in the inventory. |
| `skills/osp-decompose/SKILL.md` | State that a standalone refactor uses tickets, not child Ks. |
| `skills/osp-feature/SKILL.md`, `skills/osp-bug/SKILL.md`, `skills/osp-architecture/SKILL.md` | Boundary: refactor goes to `osp-refactor`. |
| `skills/osp-workflow/SKILL.md`, `skills/osp-workflow/protocol.md` | Six workflows; refactor review/branch/acceptance contracts. |
| `roles/am/role.toml` | Add the `RF` menu entry. |
| `skills/osp-help/SKILL.md`, `docs/README.md` | Six workflows; refactor type/lanes/skills. |
| `docs/sad/01,04,05,06,09` | Sixth type, lifecycle, budget, skill group, decision log. |
| `docs/trd/2026-12-05-refactor-workflow.md` | Change-level TRD for this implementation. |
| `tests/test_osp_refactor_route.py`; `tests/test_osp_routing.py`; `tests/test_osp_bug_route.py` | New route/contract tests and boundary updates. |

## Failure and degradation

| Condition | Response |
|---|---|
| The suite is red before the baseline | Block the refactor; fix the red through a Bug first. |
| No reliable behavior signal | Add public-behavior characterization tests; if impossible, block. |
| A batch breaks the baseline | The batch is not done; split or revert it. |
| A behavior change is discovered | Stop; re-triage to Feature. |
| A public API/schema/data change is required | Stop; Architecture decision + delivery, not a refactor. |
| The target is a one-way door | ADR + target ticket; never skip the decision. |
| Test assertions must change | Behavior changed; stop and re-triage. |
| The client is silent at target or acceptance | Block; never auto-approve. |
| A drive-by refactor appears inside a Feature/Bug | Reject; create a standalone refactor item. |
| No subagent for the scan | Main agent scans read-only and records the degradation. |

## Test and implementation plan

1. Add the entry, two routes, and the Refactor Spec template.
2. Update triage, the rubric, the AM menu, the workflow core, help, and the
   README.
3. Add the refactor modes to baseline, build, implement-spec, code-review, and
   integrated acceptance; update doc-review and the boundary notes.
4. Update the SAD views and the decision log; add the change TRD.
5. Add the refactor route tests and update the routing/bug boundary tests.
6. Run `pytest -q`, the docs index, and the SAD check; record the evidence.
7. Run a tabletop of both lanes with a synthetic refactor parent.
8. Rebuild the plugin only after the parallel workflow sessions land.

## Tabletop walkthrough (2026-12-05)

Synthetic `K910` (T-small/T-medium) and `K911` (T-large) were walked through
both lanes:

- `K910`: framing + eight-section Refactor Spec -> targeted inventory ->
  behavior baseline -> target design -> `osp-build` refactor-mode batches ->
  refactor lens -> merge+accept. One checkpoint for T-small, target+accept for
  T-medium; no child Ks.
- `K911`: parent Refactor Spec -> full scan -> behavior baseline -> target
  design (change TRD + ADR + SAD deltas) -> `osp-doc-review` -> target ticket ->
  expand/migrate/contract tickets via `osp-implement-spec` refactor mode on one
  branch -> per-ticket baseline verify + refactor lens -> `osp-propagate` ->
  post review -> `osp-integrated-acceptance` refactor mode -> merge.

The walkthrough confirmed the behavior baseline stays green, the target is
named, a behavior change would stop the workflow, and no child Ks or per-ticket
merges exist. It is a desk-check, not a real refactor pilot.

## Evidence (2026-12-05)

- `.venv/Scripts/python -m pytest -q` -> `220 passed`.
- `python scripts/osp_docs_index.py rebuild` / `check` -> `index: OK (134
  entries)`.
- `python scripts/osp_sad_check.py` -> `sad: OK (14 files, version 0.3.1)`.
- Change-level TRD: `docs/trd/2026-12-05-refactor-workflow.md`.
- New skill/routes/template: `osp-refactor`, `refactor-agile.md`,
  `refactor-architecture.md`, `templates/spec/refactor-spec.md`.
- Modes/lens: baseline refactor, build/implement-spec refactor, code-review
  refactor lens, integrated-acceptance refactor.
- The tabletop is recorded above.

## Acceptance criteria

- [x] `osp-refactor` exists with two routes and a Refactor Spec template with
      the eight fixed sections.
- [x] Triage has the `refactor` type, five-signal rubric, lanes, budget, and
      routing; the AM menu has `RF`.
- [x] The agile and architecture stage tables match this Spec.
- [x] `osp-baseline`, `osp-build`, `osp-implement-spec`, `osp-code-review`, and
      `osp-integrated-acceptance` have the refactor modes/lenses described here.
- [x] Feature/Bug/Architecture boundaries and `osp-decompose` point refactors to
      `osp-refactor`; no child Ks and no pure refactor child.
- [x] The protocol, help, README, SAD 01/04/05/06/09, and the change TRD are
      updated.
- [x] The new/updated tests pass; docs index and SAD checks are green.
- [x] A tabletop of both lanes is recorded.
- [x] No new document type, server, database, console, terminal CLI, worktree,
      or PR path is introduced.

## Write-back check

- [x] New architectural decision made? → ADR
      `docs/adr/2026-12-05-refactor-as-sixth-workflow.md` with the
      plain-language summary.
- [x] Conventions or architecture changed? → update the SAD views/decision log
      and the change-level TRD.
- [x] Project structure changed? → refresh the digest with
      `python scripts/osp_init.py`.
- [x] Docs index updated? → `python scripts/osp_docs_index.py rebuild` and
      `check`.
