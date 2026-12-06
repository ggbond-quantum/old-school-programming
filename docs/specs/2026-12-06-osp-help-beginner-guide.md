---
id: spec-2026-12-06-osp-help-beginner-guide
type: spec
work_item: K70
status: satisfied
supersedes: null
owner: architect
created: 2026-12-06
---

# Spec: osp-help — a static beginner guide to the six workflows

- Date: 2026-12-06
- Status: satisfied (implemented 2026-12-06)
- traces_to: none (T-small/T-medium; no PRD)
- Tech refs: SAD [05 Building block view](../sad/05_building_block_view.md), SAD [06 Runtime view](../sad/06_runtime_view.md), and the six workflow skills under `skills/osp-feature/`, `skills/osp-bug/`, `skills/osp-refactor/`, `skills/osp-experiment/`, `skills/osp-architecture/`, `skills/osp-algorithm/`.

## Background

The current `osp-help` is a ~150-line orientation catalog: a ten-role map, a
30+ skill map, intent routing, completion detection, and state-file reads. A
beginner who asks "how do I use OSP?" gets a maintainer's index, not a usage
guide. SAD 06 defines exactly six user-facing lifecycles, and SAD 05 lists
`osp-help` as a lifecycle skill.

This Spec narrows `osp-help` to a static, one-screen guide for those six
workflows. It is user-invoked (not agent-invoked), does not read `.osp/` state
(that is `/osp-status`), does not explain steps or blocks (that is `/osp-why`),
and does not list roles or skills. No ADR: this is a reversible content change
to one skill, not an architecture decision.

## Design decisions

1. **Pure static guide.** Six workflows are the whole answer. No `.osp/` reads,
   no role map, no skill map, no completion detection.
2. **One six-row table.** Columns: Workflow (menu code) | Use it when | Don't
   use it when | First step | What you decide.
3. **Self-contained, detail on demand.** The table lives in `SKILL.md`; the
   footer points to SAD 06 and the six workflow skills. The agent opens them
   only when the user asks for more detail.
4. **Beginner language.** The SKILL.md is English; the agent answers in the
   user's language. Plain outcomes first; terms only when needed; no role names
   in the default output.
5. **User-invoked.** `/osp-help` stays a skill invocation. No `HP` item in the
   AM menu, and no Chinese trigger metadata; the user calls the skill explicitly.
6. **Blast radius.** Update the four cross-test assertions, add
   `tests/test_osp_help.py`, update SAD 05's descriptive line and
   `docs/README.md`. No plugin rebuild, no new document type.

## Content contract

### Front-matter

```yaml
name: osp-help
description: 'Explain how to use OSP: the six user-facing workflows — Feature, Bug, Refactor, Experiment, Architecture, and Algorithm — with when to use each, when not to, the first step, and what the user decides. Use when the user explicitly asks how to use OSP, which workflow to choose, or where to start. This skill does not read project state and does not list roles or skills.'
```

### Body

> Answer in the user's language. Keep menu codes and command names unchanged.
> Use plain words first; explain a term only when it is needed. Do not list
> roles or skills.

#### How to start

OSP has six user-facing workflows. All six start with `/osp-triage`, which
classifies the request and creates a work item. `osp-workflow` is the shared
engine behind them, not a seventh choice.

In every workflow, OSP first confirms the problem and what "done" means, then
works in small steps and shows you proof that each step works, then asks you for
the decision or acceptance that workflow needs. If this project has no `.osp/`
yet, run `/osp-init` first.

#### The six workflows

| Workflow (menu code) | Use it when | Don't use it when | First step | What you decide |
|---|---|---|---|---|
| **Feature** [FT] | You want a new or changed product behavior: a capability, a flow, or a visible result. | Something existing is broken (Bug), you only restructure code (Refactor), or you need evidence rather than product code (Experiment). | `/osp-triage`, then confirm the problem and what done means. | What problem to solve, what counts as done, and the final acceptance. |
| **Bug** [BG] | Existing behavior is wrong and you can reproduce it: a defect, a regression, a crash, or a wrong result. | You want new or changed behavior (Feature), a behavior-preserving restructure (Refactor), or the cause is not reproducible yet (a separate diagnostic Experiment). | `/osp-triage`; OSP records a reproduction before fixing. | The observed problem and the fix acceptance. |
| **Refactor** [RF] | You want to restructure, split, merge, rename, or remove internal code without changing public behavior. | The behavior changes (Feature), a defect is being fixed (Bug), or there is no code to change (Architecture). | `/osp-triage`; OSP records how the current behavior works before changing the structure. | The structural target and the final result. |
| **Experiment** [EX] | You need evidence for a question: diagnose a non-deterministic bug, validate a hypothesis, or compare candidates; no product code. | You want production behavior (Feature), a reproducible fix (Bug), or a metric-driven algorithm comparison (Algorithm). | `/osp-triage`; for a validation, OSP agrees the test plan with you before running. | The metric and test plan (validation), or confirm the finding (diagnostic). |
| **Architecture** [AR] | You need a standalone structural decision: module boundaries, a migration shape, or a public contract, with no product feature. | The work delivers product behavior (Feature) or code restructuring (Refactor), or it is part of a specific Feature/Bug that has its own architecture step. | `/osp-triage`; OSP writes a decision record with a plain-language summary. | The architecture decision itself. |
| **Algorithm** [AL] | You want to formalize a problem, define a metric, compare candidates, and prove the result with experiments. | You only need one hypothesis tested (Experiment), or you want production feature work (Feature). | `/osp-triage`; OSP formalizes the problem before asking you to approve the metric. | The metric, the test plan, and the final conclusion. |

#### If you are not sure

Describe your situation in one sentence; OSP will classify it. For "where am I /
what's next", use `/osp-status`. For "why did this happen / explain again", use
`/osp-why`.

For details, read `docs/sad/06_runtime_view.md` (the six lifecycles) and the
matching workflow skill: `skills/osp-feature/SKILL.md`,
`skills/osp-bug/SKILL.md`, `skills/osp-refactor/SKILL.md`,
`skills/osp-experiment/SKILL.md`, `skills/osp-architecture/SKILL.md`,
`skills/osp-algorithm/SKILL.md`. Never invent a seventh workflow or a menu code.

### Procedure

1. For the general request, render "How to start", the six-row table, and the
   pointers in the user's language.
2. For a question about one workflow, keep the row's answer and expand it from
   the matching `skills/osp-*/SKILL.md`; stay in plain language.
3. For "where am I / what next", point to `/osp-status`; do not read `.osp/`
   yourself.
4. For "why" or "explain again", point to `/osp-why`.
5. Never add a seventh workflow, a role catalog, a skill catalog, or an invented
   menu code.

### Boundaries

- No `.osp/` state reading; `/osp-status` owns that.
- No step or block explanations; `/osp-why` owns that.
- No role or skill catalog; the six workflows are the answer.
- No implementation or file edits.
- No seventh workflow or invented menu code.

## Acceptance criteria

- [x] `skills/osp-help/SKILL.md` contains the front-matter description and the
      content contract above, with exactly six workflow rows and the five
      columns; it has no role map, skill map, intent routing, completion
      detection, or state-read procedure, and is at most 100 lines.
- [x] The skill instructs the agent to answer in the user's language, use plain
      words first, keep menu codes and command names unchanged, and never add a
      seventh workflow, role catalog, skill catalog, or invented menu code.
- [x] `tests/test_osp_help.py` asserts the six workflow names, the six menu codes
      `[FT] [BG] [RF] [EX] [AR] [AL]`, the five column headers, `/osp-triage`,
      `/osp-status`, `/osp-why`, the `docs/sad/06_runtime_view.md` path, the six
      `skills/osp-*/SKILL.md` paths, the absence of `Role map` and `Skill map`,
      and a 100-line cap; it passes.
- [x] The four cross-tests are updated: `tests/test_osp_bug_route.py` no longer
      requires the old `Bug workflow; repro first` phrase in help;
      `tests/test_osp_experiment_route.py` no longer requires
      `diagnostic and validation lanes` in help;
      `tests/test_osp_architecture_lane.py` no longer requires the seven
      T-large lane skill names in help; `tests/test_osp_refactor_route.py` still
      requires `osp-refactor` and `[RF]`. `uv run pytest -q` passes.
- [x] SAD 05 states that `osp-help` is a beginner usage guide for the six
      workflows (one line); `docs/README.md` has a one-line `/osp-help` pointer;
      `python scripts/osp_docs_index.py rebuild` and `check` pass;
      `python scripts/osp_sad_check.py` passes.
- [x] No AM menu change, no new document type, no plugin rebuild.

## Write-back check

- [x] New architectural decision made? → No; the implementation worklog is
      written with the commit (no architecture change)
- [x] Architecture changed? → SAD 05's descriptive line only; the release gate
      owns the version pair
- [x] Non-trivial technical requirements? → No change TRD
- [x] Project structure changed? → No

## Evidence

- Baseline: `6c64329a95fd7d7a137f569e2d109bfa285bc197` (`master`); no commit created.
- `uv run pytest -q` → 243 passed in 67.32s.
- Affected tests (`tests/test_osp_help.py` plus the four route tests) → 45 passed in 0.28s.
- `python scripts/osp_docs_index.py rebuild` → index rebuilt; `check` → OK (147 entries).
- `python scripts/osp_sad_check.py` → OK (14 files, version 0.3.1).
- Files: `skills/osp-help/SKILL.md`, `tests/test_osp_help.py`,
  `tests/test_osp_bug_route.py`, `tests/test_osp_experiment_route.py`,
  `tests/test_osp_architecture_lane.py`, `docs/sad/05_building_block_view.md`,
  `docs/README.md`.
- Not changed: `roles/am/role.toml`, the six workflow skills, the plugin, and any
  document type.

## Out of scope

- State-aware "where am I / what next" (`/osp-status`) and step/block
  explanations (`/osp-why`).
- Role and skill catalogs, the seven T-large lane skills, and any internal stage
  table.
- A new AM menu item, Chinese trigger metadata, and a plugin rebuild.
- Changing the six workflows themselves.

## Test plan

- Add `tests/test_osp_help.py` with the assertions above.
- Update the four cross-tests named in the acceptance criteria.
- Run `uv run pytest -q`, `python scripts/osp_docs_index.py rebuild`,
  `python scripts/osp_docs_index.py check`, and `python scripts/osp_sad_check.py`.

## Risks

- **Drift.** If a workflow name or menu code changes, the help table goes stale.
  Mitigation: the new test guards all six names and codes; the footer points to
  SAD 06 and the workflow skills; a workflow change updates the help in the same
  work item.
- **Old assertions.** Removing the catalog breaks four grep assertions. The Spec
  lists each update so the implementation does not "fix" the tests by
  re-bloating the help.
- **Menu codes are AM-local.** A user in another role may not see `[FT]`; the
  workflow names and the `/osp-triage` first step still work, and the help is
  explicit-invocation only.
