---
id: trd-2026-12-05-refactor-workflow
type: trd
work_item: K66
status: accepted
supersedes: null
owner: architect
created: 2026-12-05
---

# Change TRD — Refactor workflow

- Date: 2026-12-05
- Work item: K66
- Related Spec: [2026-12-05-refactor-workflow-design.md](../specs/2026-12-05-refactor-workflow-design.md)
- Related ADR(s): [2026-12-05-refactor-as-sixth-workflow.md](../adr/2026-12-05-refactor-as-sixth-workflow.md)

## Context

Refactoring had no explicit workflow. This change adds the sixth type
`refactor`: behavior-preserving delivery with a named structural target, a
behavior baseline, and expand-contract batches. It reuses the T-large scan,
document review, propagation, and integrated-acceptance machinery and extends
the existing baseline, build, implement-spec, code-review, and
integrated-acceptance skills.

## SAD views touched

| SAD view | What changes | Why |
|---|---|---|
| `01_introduction_and_goals` | Adds the sixth type and the Refactor row | The type portfolio changes. |
| `03_context_and_scope` | Scope says six work types | The system scope changes. |
| `04_solution_strategy` | S5 adds the behavior baseline for refactors | TDD is not the refactor loop. |
| `05_building_block_view` | Type workflows include `osp-refactor` | The skill portfolio changes. |
| `06_runtime_view` | Sixth lifecycle, acceptance row, budget, T-large lane note | The runtime is now implemented. |
| `08_crosscutting_concepts` | RED exception for refactors | Evidence rules change for this type. |
| `09_architecture_decisions` | New decision-log entry | The ADR is the decision source. |
| `12_glossary` | Six work types; delivery family includes refactor | The vocabulary changes. |

## Interfaces and data

- **New skill:** `osp-refactor` with `routes/refactor-agile.md` and
  `routes/refactor-architecture.md`.
- **New template:** `templates/spec/refactor-spec.md` with eight fixed sections.
- **New modes:** `osp-baseline` refactor mode, `osp-build` /
  `osp-implement-spec` refactor mode, `osp-code-review` refactor lens,
  `osp-integrated-acceptance` refactor mode.
- **Triage:** type `refactor`, five-signal rubric, 1/2/2-3 touch budget,
  `RF` menu.
- **Data/state:** a Refactor Spec at `docs/specs/<date>-refactor-<slug>.md`; a
  change TRD and ADR for T-large/one-way; expand-contract tickets in the Spec.
- **Compatibility:** no new document type, server, database, console, terminal
  CLI, worktree, or PR path.

## Constraints

- One parent branch (`refactor/K<n>-<slug>`), sequential commits, one merge.
- No child Ks; a T-large refactor uses one Spec with tickets.
- Behavior preservation is mandatory; a behavior change is a Feature; a public
  API/schema/data change is Architecture plus delivery.
- Human touches: T-small 1, T-medium 2, T-large 2-3.
- The baseline must be green before the first change and after every batch.

## Alternatives considered

| Alternative | Why rejected |
|---|---|
| Keep refactoring inside Feature/Bug | Breaks the behavior acceptance contract and invites drive-by scope creep. |
| Use `osp-architecture` with a delivery lane | Architecture is a no-code decision workflow with an ADR primary document. |
| A new execution skill | The existing Spec routing, plan, verification, review, and branch mode are reusable. |
| Split T-large refactors into child Ks | Adds a child type and board/acceptance layers; one Spec with tickets is enough. |
| Require expand-contract for every refactor | Overhead for single-caller local changes; the seam-usage test decides. |

## Test strategy

- **RED evidence:** new tests for the sixth type, the two routes, the rubric,
  the Refactor Spec template, the refactor modes/lens, the protocol, and the
  menu; boundary tests for Feature/Bug/Architecture.
- **GREEN evidence:** `.venv/Scripts/python -m pytest -q`; `python
  scripts/osp_docs_index.py rebuild` / `check`; `python scripts/osp_sad_check.py`.
- **Regression scope:** existing five workflows, triage, protocol, SAD, docs
  index, package payload, and role menus.
- **Tabletop:** a synthetic T-small/T-medium refactor and a T-large
  expand-contract refactor, recorded in the Spec.

## Rollout and rollback

- **Rollout:** normal merge to `master`; no version bump and no data migration.
- **Rollback:** revert the implementation commit; the new type, routes, and
  modes disappear together.
- **Monitoring:** the first real refactor; record touch count and any gate
  friction.

## Links

- SAD: [docs/sad/index.md](../sad/index.md)
- ADR: [2026-12-05-refactor-as-sixth-workflow.md](../adr/2026-12-05-refactor-as-sixth-workflow.md)
- Spec: [2026-12-05-refactor-workflow-design.md](../specs/2026-12-05-refactor-workflow-design.md)
- Evidence: `pytest -q`, docs index, SAD check, tabletop.
