---
id: spec-2026-12-16-osp-tickets
type: spec
work_item: null
status: satisfied
supersedes: null
owner: architect
created: 2026-12-16
---

# Spec: osp-tickets — the PM decomposition-decision skill

- Date: 2026-12-16
- Status: satisfied (implemented 2026-12-16; full suite green)
- traces_to: none (optional; no PRD-level product change)
- Tech refs: SAD `docs/sad/05_building_block_view.md`, `09_architecture_decisions.md`, `12_glossary.md` (write-back rows); no change TRD — the change is skill prose and routing, not a code module (precedent: ADR 2026-12-07)
- Related ADR: [ADR 2026-12-16 osp-tickets decomposition skill](../adr/2026-12-16-osp-tickets-decomposition-skill.md) (accepted 2026-12-16)
- Size: T-medium — multi-file skill/docs change, no code module.

## Background

Only `mvp-greenfield.md` stage 12 owns decomposition rules today. A T-medium
Feature goes to one engineer handoff even when its criteria cluster into
independent behaviors; T-large refactor lanes land all behavior as one final
batch. The handoff budget (<=2 dispatches per role per stage, `protocol.md`)
then forces oversized handoffs. `osp-tickets` gives the PM one owned place to
decide whether and how to slice, absorbing the tracer-bullet rules as OSP-owned
method (external to-tickets specs are references, not dependencies). The
retired `osp-decompose` skill (deleted in commit `d9de4f3`) already owned
coverage and skeleton rules for child decomposition; osp-tickets re-absorbs
them.

## Skill contract (skills/osp-tickets/)

Surface follows the K104 contract: `SKILL.md` <=120 lines with Trigger / Modes
/ Gates / Stop / References, description <=40 words; full body in
`references/osp-tickets.md` (<=300 lines).

- **Trigger:** PM (worker lead) before the implement dispatch in feature-agile
  T-medium; at the behavior stage of feature-refactor / bug-refactor; at
  mvp-greenfield stage 12. Not for: ticket-graph execution
  (`osp-implement-spec`), size grading (`osp-triage`), TDD and route sizing
  (`osp-build`), dispatch mechanics (osp-dispatch contract).
- **Decomposition triggers:**
  - T-medium Feature: slice when acceptance criteria cluster into >=2
    independently verifiable behaviors OR the work exceeds one fresh builder
    context. Output: sequential child Specs via the existing feature-agile
    "Child delivery" section (`parent: K<n>`, parent-branch mode); each child
    is its own delivery unit with its own implement stage and handoff.
  - T-large Feature/Bug refactor: when criteria cluster independently, plan
    multiple behavior tickets inside the parent Spec (each RED/GREEN, baseline
    green after every batch). A single-root-cause Bug fix stays one batch.
    "No child Ks", one parent branch, one merge stay unchanged.
  - MVP stage 12: osp-tickets owns slice validity; the route keeps the caps
    (1 foundation + 2-5 vertical-slice children, <=6 total).
- **Slice validity (absorbed tracer-bullet rules):** narrow complete path
  through all layers; independently demoable/verifiable with its own
  acceptance criteria and verification command; fits one fresh builder
  context; prefactor first when needed; explicit `blocked_by` edges.
- **Coverage and ordering (re-absorbed from the retired osp-decompose):**
  every parent acceptance criterion, ADR rule, and SAD view requirement is
  covered by a slice or explicitly deferred with an owner; no orphan slice.
  Order slices by dependency, then risk, then value.
- **Wide-refactor exception:** structural work slices as expand -> migrate
  batches -> contract, baseline/CI green per batch; never vertical behavior
  slices of structural batches.
- **Outputs:** child Spec skeletons or a behavior-ticket list in the parent
  Spec, `blocked_by` edges, per-slice criteria + verification, and a
  decomposition record in `.osp/plan.md`. Each child Spec skeleton carries
  title, type, size, `parent: K<n>`, `covers` (parent criterion / ADR / SAD
  view IDs), `verify` (observable evidence), `blocked_by`, the parent branch,
  and an acceptance theme.
- **Session model:** a slice is a ticket/child Spec within one item; each
  slice's engineer handoff opens its own fresh window (`--chat new`) in the
  item worktree; sequential, one writer per worktree; never a per-slice K
  number, branch, or worktree.
- **Gates/Stop:** decomposition is recorded before the implement dispatch; no
  new client gate (existing framing/decision tickets carry it). Stop at the
  decision: no implementation, no dispatch execution, no size re-grade.

## Route and contract changes (after confirmation)

1. `skills/osp-feature/routes/feature-agile.md` — T-medium: PM runs
   osp-tickets between document convergence and implement; sliced work uses
   the existing Child delivery section. Lane rules/checklist gain the pointer.
2. `skills/osp-feature/routes/feature-refactor.md` — stage 9 "behavior batch"
   becomes one-or-more behavior tickets per osp-tickets; lane rule and
   checklist wording follow; structural stages unchanged.
3. `skills/osp-bug/routes/bug-refactor.md` — stage 9 fix batch: same treatment;
   single-root-cause fix explicitly stays one batch.
4. `skills/osp-mvp/routes/mvp-greenfield.md` — stage 12 invokes osp-tickets
   for slice validity; caps and board flow unchanged.
5. `skills/osp-workflow/protocol.md` — pinned summary pointer: decomposition
   decision -> osp-tickets; T-large lane-gate "one final behavior batch"
   wording follows the ticket plural. No ownership moves.
6. `osp-build` / `osp-implement-spec` — reference pointers only; ticket-graph
   execution, TDD, sizing, parent-branch mode stay where they are.
7. `roles/pm/SOUL.md` — the stale `osp-decompose` menu row becomes
   `osp-tickets` (keep the stable `DC` menu code). No route or protocol text
   may reuse the retired `osp-decompose` name (pinned by
   `test_osp_architecture_lane.py` and `test_osp_bug_route.py`).

## Test plan

- New `tests/test_osp_tickets.py`: entry exists with the five sections and
  budgets; triggers cover T-medium / T-large / MVP; slice-validity rules,
  wide-refactor exception, session model, coverage check, skeleton fields,
  dependency/risk/value ordering, and ownership boundaries present; the four
  routes and protocol reference osp-tickets; the PM menu row names osp-tickets
  and no `roles/` file still names osp-decompose.
- `tests/test_osp_routing.py`: add `osp-tickets` to the name->path map.
- Pinned-wording audit result: no route or protocol test pinned the batch
  wording; the "final batch" pin in `test_osp_refactor_route.py` targets
  `osp-refactor.md`, which stays unchanged. The surface registry in
  `test_osp_skill_surface.py` gains `osp-tickets` (37 -> 38 expected skills).
- Budget/package/duplicate tests pass unchanged (dynamic scan); full suite
  green; docs index and SAD checks pass.

## Acceptance criteria

- [x] The ADR is accepted by the client (status `accepted`) before any route
      or test edit; evidence: ADR front-matter + decision ticket.
- [x] `skills/osp-tickets/SKILL.md` exists: five sections in order, <=120
      lines, description <=40 words; `references/osp-tickets.md` exists,
      <=300 lines; surface/budget tests pass.
- [x] osp-tickets owns the decomposition triggers (T-medium cluster/context,
      T-large behavior tickets, MVP slice validity), slice-validity rules, and
      the wide-refactor exception; evidence: `test_osp_tickets.py` green.
- [x] feature-agile T-medium references osp-tickets before implement; sliced
      work uses the existing Child delivery (`parent: K<n>`); no new branch,
      worktree, or merge rule appears.
- [x] feature-refactor and bug-refactor allow multiple behavior tickets in the
      parent Spec; "No child Ks", one parent branch, one merge unchanged; a
      single-root-cause Bug fix stays one batch; updated route tests green.
- [x] mvp-greenfield stage 12 invokes osp-tickets; child caps unchanged.
- [x] Ticket-graph execution stays in osp-implement-spec; sizing in
      osp-build/triage; the duplicate-sentence test reports no new duplication.
- [x] Session model recorded: one fresh engineer window per slice in the item
      worktree, sequential, one writer; no per-slice K/branch/worktree.
- [x] `test_osp_tickets.py` added; routing map updated; full suite green; docs
      index and SAD checks pass.
- [x] Coverage check, skeleton fields (`covers`, `verify`, `blocked_by`,
      parent branch, acceptance theme), and dependency/risk/value ordering are
      in `references/osp-tickets.md`; evidence: `test_osp_tickets.py` green.
- [x] `roles/pm/SOUL.md` menu row names `osp-tickets` with the `DC` code; no
      stale `osp-decompose` reference remains under `roles/`.
- [x] osp-dispatch / orca-adapter files are untouched (out of scope).

## Out of scope

- The osp-dispatch / orca-adapter / protocol contract duplication merge —
  deferred to its own ADR (recorded as a follow-up in the ADR above).
- Any change to dispatch hard rules, attention budgets, or client gates.
- Any code module, script, or hook change.

## Write-back check

After all criteria pass, close the loop before declaring done:

- [x] New architectural decision made? → the ADR above is the record; status
      flipped to accepted on client confirmation (2026-12-16).
- [x] Architecture changed? → SAD 05 BB3 row, 09 decision log + ADR index, and
      12 glossary updated.
- [x] Non-trivial technical requirements? → none; no change TRD (skill prose).
- [x] Project structure changed? → digest refreshed via `scripts/osp_init.py`;
      docs index rebuilt; `osp_sad_check.py` OK.
