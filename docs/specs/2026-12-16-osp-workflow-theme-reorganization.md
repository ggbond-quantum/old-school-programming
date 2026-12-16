---
id: spec-2026-12-16-osp-workflow-theme-reorganization
type: spec
work_item: null
status: satisfied
supersedes: null
owner: architect
created: 2026-12-16
---

# Spec: osp-workflow theme reorganization — one contract theme per file

- Date: 2026-12-16
- Status: satisfied (client confirmed 2026-12-16; implemented and verified 2026-12-16)
- traces_to: none (no PRD-level product change)
- Tech refs: SAD `docs/sad/05_building_block_view.md`, `09_architecture_decisions.md`, `12_glossary.md` (write-back rows); no change TRD — contract prose reorganization, not a code module
- Related ADR: [ADR 2026-12-16 osp-workflow theme reorganization](../adr/2026-12-16-osp-workflow-theme-reorganization.md) (accepted; client acceptance was the first gate)
- Size: T-large — behavior-preserving structural reorganization of the shared contract surface; refactor method (expand -> migrate -> contract), baseline green per batch.

## Background

`skills/osp-workflow/` holds the shared contracts every lead and route loads.
`protocol.md` is 605 of ~1030 directory lines and mixes eight concerns;
`orca-adapter.md` repeats four of its sections; role-duty prose duplicates the
`roles/` packages. The client asked for one theme per file, orca-adapter
folded into the workflow, and no role-duty detail in the shared directory.
The theme inventory was reviewed and confirmed on 2026-12-16: eight themes,
review and pipeline as separate files.

## Target layout (skills/osp-workflow/)

| File | Theme | Content source |
|---|---|---|
| `README.md` | index | file table + ownership map rewritten for the new layout |
| `doc-system.md` | document system | existing content + protocol "Document tiers" (Feature/Bug/Experiment tables, L72-117) + the docs-index half of "Worklog and docs index" (L259-260) |
| `dispatch.md` (new) | task handoff and dispatch | protocol: Stage handoff (436-451), Stage convergence and handoff budget (453-473), Placement self-check (415-434), Worker order (500-514), Presentation assignment (516-533), Triggers/threads/channels (535-555), Size history and route switching (576-589), pipeline wake rules; orca-adapter.md in full (deduplicated); Lead roles reduced to the assignment table (router=AM: type/size grading and intake; worker lead=PM: route execution and delivery commits) |
| `delivery-git.md` (new) | git commit gate and commit norms | protocol: Commit request (193-217), Delivery commit flow (219-248), Commit messages (262-272), Stage PR (274-279), Worker-lead state commits (281-286, rule only), Branch model (288-318), Merge queue (320-332) |
| `review.md` (new) | review contract | protocol: Review timing & depth (168-176), Feature/Bug/Experiment matrices (119-166), severity (189-191), reviewer gate-artifact bullets (215-217) |
| `protocol.md` (narrowed, name kept) | stage pipeline and gates | Shared stage pipeline 0-15 (8-70), Merge and accept (557-566), Writeback and close (568-574), Done gate and parent (591-605); pointers to the four sibling files and to route/type owners |
| `teaching.md` | teaching norms | unchanged |
| `roundtable.md` | collaboration method | unchanged |
| `osp-worklog.md` | worklog record contract | existing minus skill-era front-matter and "this skill" wording; §4 route-lead checklist moves to the lead role packages |

`orca-adapter.md` is deleted after its content merges into `dispatch.md`.

## Content leaving osp-workflow (owner moves, pointers stay)

| Content | New owner | Pointer left in |
|---|---|---|
| T-large refactor lane gates (protocol L334-372) | `feature-refactor.md` / `bug-refactor.md` (execution detail already there; the gate chain moves) | `protocol.md` |
| Experiment checks and freeze (L392-404) | `osp-experiment` | `protocol.md` |
| P0 containment (L406-413) | `osp-bug` | `protocol.md` |
| Bug/Experiment children handoffs (L374-390) | `osp-bug` / `osp-experiment` | `dispatch.md` |
| Router/worker-lead duty prose (L484-492), presentation detail, state-commit detail | `roles/am/`, `roles/pm/` packages | assignment lines in `dispatch.md` / `delivery-git.md` |
| Worklog §4 route-lead two-commit checklist | lead role packages | `osp-worklog.md` |
| Type/size rubric detail | stays in `osp-triage` (AM-loaded) | one assignment line in `dispatch.md` |

## Invariants (behavior-preserving)

- No gate, budget, hard rule, dispatch limit, or ownership semantics change.
- Every rule keeps exactly one owner; moved text keeps its pinned wording
  where tests assert it (re-point the test path, not the rule).
- Frozen documents (accepted ADRs/Specs, worklogs, archived docs) are never
  edited; their historical protocol.md references stay as written.
- `protocol.md` keeps its filename; section names that survive keep their
  exact headings so named-section references resolve after re-pointing.

## Change list (refactor batches)

**Batch 1 — expand (new files, nothing deleted):**
1. Create `dispatch.md`, `delivery-git.md`, `review.md` from the mapped
   protocol sections + orca-adapter content; assignment-only role table.
2. `doc-system.md` gains the Document tiers tables; `osp-worklog.md` loses
   skill-era front-matter/wording (checklist stays until batch 3).

**Batch 2 — migrate (pointers and narrowing):**
3. Narrow `protocol.md` to pipeline + gates + pointers; move lane gates into
   the two refactor routes; Experiment/P0/child-handoff rules into
   `osp-experiment` / `osp-bug` (verify no duplication with existing text).
4. Re-point living references: `skills/**`, `roles/**` (SKILL.md + SOUL.md),
   `scripts/osp_commit_gate.py` and `scripts/osp_package.py` message strings
   (text only, no logic), root `README.md`, `docs/CONTEXT.md` if it names a
   moved section. Grep `osp-workflow/protocol.md`, `orca-adapter`, and named
   sections ("Branch model", "Delivery commit flow", "Presentation",
   "Stage handoff", "T-large refactor lane gates") to build the exact list.
5. Role packages gain the duty prose and the worklog checklist; README file
   table + ownership map rewritten.
6. Update tests: re-point pinned paths/sections in `test_osp_orca_adapter.py`
   (retarget to dispatch.md), `test_osp_super_agent_layer.py`,
   `test_osp_dispatch_placement.py`, `test_osp_dispatch_session_branch.py`,
   `test_osp_bug_route.py`, `test_osp_feature_route.py`,
   `test_osp_experiment_route.py`, `test_osp_architecture_lane.py`,
   `test_osp_trigger.py`, `test_osp_tickets.py`, and any other hit; add
   `tests/test_osp_workflow_themes.py` (see test plan).

**Batch 3 — contract:**
7. Delete `orca-adapter.md`; remove the worklog checklist from
   `osp-worklog.md` (now in role packages); final duplicate-sentence and
   surface scans; full suite green.

## Test plan

- New `tests/test_osp_workflow_themes.py`: the nine-file set exists and
  `orca-adapter.md` is absent; `protocol.md` no longer contains moved section
  headings (Commit request, Branch model, Review timing, T-large refactor
  lane gates, Triggers); `dispatch.md` carries handoff/budget/placement/
  presentation/triggers plus the Orca prohibitions and the assignment table;
  `delivery-git.md` carries commit request/flow/messages/branch/merge queue;
  `review.md` carries the three matrices and severity; no role-duty prose
  remains (pinned absence of the router/worker-lead duty sentences); README
  table lists exactly the theme files.
- Existing pinned tests re-pointed, not weakened: every assertion that moved
  keeps its wording at the new path.
- Surface/budget/package/duplicate-sentence tests pass; full suite green;
  docs index and SAD checks pass.

## Acceptance criteria

- [x] The ADR is accepted by the client (status `accepted`) before any file
      move or test edit.
- [x] The nine-file layout exists; `orca-adapter.md` deleted; its rules live
      in `dispatch.md` with no duplicated sentence against protocol files.
- [x] `protocol.md` holds only pipeline + gates + pointers (~150 lines);
      section headings that survive are unchanged.
- [x] `dispatch.md` owns handoff, budget, placement, worker order,
      presentation assignment, triggers/channels, size-history switching,
      and the merged Orca adapter rules; role content is assignment-only.
- [x] `delivery-git.md` owns the commit gate, commit flow, messages, stage
      PR, state commits, branch model, merge queue; `review.md` owns timing,
      three matrices, severity, reviewer artifacts.
- [x] Lane gates live in the refactor routes; Experiment/P0/child-handoff
      rules in their type skills; pointers remain; no rule gains a second
      owner (duplicate-sentence test green).
- [x] Role-duty prose and the worklog checklist live in `roles/` packages;
      no duty prose remains under `skills/osp-workflow/`.
- [x] Living references re-pointed (skills, roles, script message strings,
      README, CONTEXT.md); frozen documents untouched.
- [x] `test_osp_workflow_themes.py` added; pinned tests re-pointed; full
      suite green; docs index and SAD checks pass.
- [x] No gate, budget, or hard-rule semantics changed (review diff shows
      moves and pointer edits only).

## Out of scope

- Any change to dispatch hard rules, attention budgets, client gates, or
  review depth policy.
- Any skill surface addition/removal (no SKILL.md count change).
- Any code logic change (script edits are message strings only).
- Renaming `protocol.md` (rejected in the ADR).

## Write-back check

After all criteria pass, close the loop before declaring done:

- [x] New architectural decision made? → the ADR above; flip status on
      client acceptance.
- [x] Architecture changed? → SAD 05 BB1 description (file list), 09 decision
      log + ADR index, 12 glossary if terms change; decision log row.
- [x] Non-trivial technical requirements? → none; no change TRD.
- [x] Project structure changed? → refresh the digest:
      `python scripts/osp_init.py`