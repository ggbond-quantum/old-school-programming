---
id: spec-2026-12-03-five-workflow-split-implementation
type: spec
work_item: K49
status: satisfied
supersedes: null
owner: am
created: 2026-12-03
---

# Spec: Five Workflow Split Implementation

- Date: 2026-12-03
- Status: satisfied
- traces_to: [ADR five workflow split](../adr/2026-12-03-five-workflow-split.md); TRD [02](../trd/2026-12-02-super-agent-workflow/02-lifecycle-and-gates.md)

## Goal

Turn `osp-workflow` into an internal core and make five type workflows the
user-facing entries: `osp-feature`, `osp-bug`, `osp-experiment`,
`osp-architecture`, and `osp-algorithm`. Feature is complete; Bug is
interface-only; Experiment and Architecture carry basic content; Algorithm is
integrated without being rewritten.

## Scope

In scope:

- the five top-level workflow skills and their trigger descriptions;
- `osp-workflow` as the internal core;
- `osp-triage` as the routing table and size-rubric owner;
- moving the Feature routes and `triage.md`;
- the AM menu, `osp-help`, `docs/README`, tests, and the plugin payload
  references;
- the ADR and this Spec.

Out of scope:

- the detailed Bug route (separate session);
- the detailed Experiment route (separate session);
- the detailed Architecture route (separate session);
- changes to the execution/merge/review stages;
- Orca dispatch/merge implementation.

## File layout

```
skills/osp-workflow/
  SKILL.md                  # internal core; shared stages; not user-facing
  protocol.md               # shared gates, commit/worklog, review matrix, handoff
skills/osp-triage/
  SKILL.md                  # type/family/size + type -> workflow table
  triage.md                 # five-signal size rubric (moved from osp-workflow)
skills/osp-feature/
  SKILL.md                  # trigger, size route, shared references
  routes/feature-agile.md   # moved
  routes/feature-architecture.md
skills/osp-bug/
  SKILL.md                  # interface only
skills/osp-experiment/
  SKILL.md                  # basic content
skills/osp-architecture/
  SKILL.md                  # basic content
skills/osp-algorithm/
  SKILL.md                  # existing, integrated
```

`osp-workflow` no longer owns the Feature routes or the size rubric.

## Work breakdown

### 1. ADR

Write `docs/adr/2026-12-03-five-workflow-split.md`; status accepted.

### 2. Core: `osp-workflow`

- Change the description to an internal core: "Internal core; the five
  workflows invoke it. Do not invoke directly."
- Remove the user-facing trigger and the Feature route selection from the
  playbook.
- Keep the shared stages: intake, framing, specify, session checklist and board,
  role cast, capability routing, execute, review, merge, accept, writeback.
- Keep `protocol.md` as the shared gate reference.
- Point to `osp-triage` for type/family/size and to the five workflows for
  type-specific stages.

### 3. `osp-triage`

- Move `osp-workflow/triage.md` to `osp-triage/triage.md`; update references.
- Add a **Workflow routing** section:

| Type | Workflow | Trigger |
|---|---|---|
| feature | `osp-feature` | new or changed product behavior |
| bug | `osp-bug` | existing behavior is wrong and a repro exists |
| experiment | `osp-experiment` | hypothesis, controlled variables, algorithm validation; also non-deterministic Bug / Feature spike / Algorithm validation as a child |
| architecture | `osp-architecture` | standalone structural decision; no product feature |
| algorithm | `osp-algorithm` | formalized algorithm design, metric, baseline, child experiments |

- Add the condition rules: non-deterministic Bug → Experiment child; Feature
  spike → Experiment child; Algorithm validation → Experiment child; Bug scope
  change → Feature re-triage.

### 4. `osp-feature`

- New `SKILL.md`: trigger description, first step `osp-triage`, size route
  (T-small/T-medium -> `routes/feature-agile.md`; T-large ->
  `routes/feature-architecture.md`), shared references.
- Move `feature-agile.md` and `feature-architecture.md` from
  `osp-workflow/routes/` to `osp-feature/routes/`.
- Update references in the route files, `osp-workflow`, roles, docs, and tests.

### 5. `osp-bug` (interface)

- Trigger description: existing behavior wrong, a repro is required.
- Contract: primary Spec; repro precondition; smallest fix; regression test;
  non-deterministic → Experiment child; scope change → Feature; shared
  `osp-workflow/protocol.md`.
- A "Detailed route" note says the stage table is owned by a separate session;
  no full stage table yet.

### 6. `osp-experiment` (basic)

- Trigger: hypothesis testing, controlled-variable experiment, algorithm
  validation; also the child of a Bug/Feature/Algorithm.
- High-level stages: question/hypothesis → protocol (variables, controls,
  metric, stopping rule, budget) → instrument TDD (RED/GREEN) → run → verdict →
  writeback to the parent.
- Primary doc: `docs/specs/<date>-<slug>.md` from
  `templates/experiment-spec.md`; child row with `parent` and `blocked_by`.
- No production code.

### 7. `osp-architecture` (basic)

- Trigger: standalone architecture decision; ADR/TRD; no product feature.
- High-level stages: intake → full-repo scan → domain model → codebase design
  → architecture design → review → decision (ADR/TRD accepted). UX only when
  user-visible.
- Primary docs: ADR + TRD; no product PRD.
- References `osp-architecture-design`, `osp-domain-modeling`,
  `osp-codebase-design`.

### 8. `osp-algorithm`

- Keep the existing content.
- Add the trigger description, the first step `osp-triage`, the shared
  `osp-workflow/protocol.md` reference, and the Experiment child rule.
- Do not rewrite the algorithm procedure.

### 9. Menu, help, docs, tests

- `roles/am/role.toml`: replace the single `WF` menu with five items:
  `FT` Feature, `BG` Bug, `EX` Experiment, `AR` Architecture, `AL` Algorithm.
- `skills/osp-help/SKILL.md`: list the five workflows; mark `osp-workflow` as
  the internal core.
- `docs/README.md`: list the five workflows and the core.
- `tests/test_osp_routing.py`: add the five workflows to the domain-skill list
  (descriptions need "Not for"); update any `osp-workflow/routes` references.
- Update any role, doc, or test reference to the moved files.

## Acceptance criteria

- [x] `osp-workflow` is an internal core; its description says it is invoked by
      a workflow, not a user entry.
- [x] `osp-triage` owns the type → workflow table and the size rubric.
- [x] `osp-feature` owns the two Feature routes; the routes are moved and all
      references updated.
- [x] `osp-bug` exists as an interface with the repro precondition, scope-change
      rule, non-deterministic → Experiment rule, and shared-gate reference.
- [x] `osp-experiment` exists with the high-level stages, Experiment Spec, and
      parent/blocked_by rules.
- [x] `osp-architecture` exists with the high-level stages and ADR/TRD primary
      docs.
- [x] `osp-algorithm` is integrated with triage, the shared protocol, and the
      Experiment child rule.
- [x] The AM menu has five workflow items; `osp-help` and `docs/README` list the
      five workflows and the core.
- [x] The routing test passes; the full suite passes.
- [x] The five workflow descriptions contain distinct positive triggers and a
      "Not for" boundary.
- [x] All skill text is English.

## Implementation evidence

- Commits: `d74b28b` (core + triage + Feature routes), `7e7ecd8` (Bug/Experiment/Architecture + Algorithm), `d525104` (AM menu/help/docs/tests).
- Tests: `uv run pytest -q` -> 143 passed.
- Docs index: 98 entries.
- `osp-workflow` is the internal core; `osp-triage` owns the type → workflow table and `triage.md`; Feature routes live under `skills/osp-feature/routes/`.
- Bug is an interface; Experiment and Architecture are basic; Algorithm is integrated.
- The AM menu has `FT`/`BG`/`EX`/`AR`/`AL`.

## Test plan

- `uv run pytest -q tests/test_osp_routing.py tests/test_osp_package.py tests/test_osp_board.py`
- `uv run pytest -q`
- `python scripts/osp_docs_index.py rebuild && python scripts/osp_docs_index.py check`
- Grep for `osp-workflow/routes` and `osp-workflow/triage.md`; every reference
  must point at the new location.

## Commit split

1. `docs(adr): split the OSP workflow into five type workflows` (ADR + Spec).
2. `refactor(workflow): make osp-workflow the internal core` (core + triage
   move + routing table).
3. `feat(workflow): add the Feature workflow and move its routes`.
4. `feat(workflow): add the Bug interface and the Experiment/Architecture basics`.
5. `feat(workflow): integrate Algorithm and update the AM menu/help/docs/tests`.
6. `docs(spec): record the five workflow split evidence` (worklog + board close).

## Out of scope

- Detailed Bug, Experiment, and Architecture routes.
- Changes to the implementation/review/merge stages.
- Orca dispatch/merge internals.
- Plugin packaging; rebuild after the other sessions' WIP lands.
