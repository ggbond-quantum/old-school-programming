---
id: spec-2026-12-03-experiment-route-implementation
type: spec
work_item: K56
status: satisfied
supersedes: null
owner: r-analyst
created: 2026-12-03
---

# Spec: Experiment route implementation

- Date: 2026-12-03
- Status: satisfied
- traces_to: ADR [Experiment route structure](../adr/2026-12-03-experiment-route-structure.md); ADR [Five workflow split](../adr/2026-12-03-five-workflow-split.md); TRD [01](../trd/2026-12-02-super-agent-workflow/01-object-model.md) / [02](../trd/2026-12-02-super-agent-workflow/02-lifecycle-and-gates.md) / [05](../trd/2026-12-02-super-agent-workflow/05-state-layout-and-file-contracts.md)
- Tech refs: `skills/osp-experiment/`, `skills/osp-triage/`, `skills/osp-workflow/protocol.md`, `templates/experiment-spec.md`, `boundaries/` handoff lines in `osp-bug`, `osp-feature`, `osp-algorithm`

## Background

The five-workflow split made `osp-experiment` a user-facing entry with basic
content; it deferred the detailed stage table, evidence contract, and role
handoffs to this session. The accepted ADR defines two lanes (diagnostic and
validation), a parent-covered human budget, a Git-commit freeze, three-layer
instrument evidence, run records, pre-registered analysis, and a single-branch
workspace. This Spec implements the ADR as a thin sequencing layer over the
existing role, commit, review, merge, and attention gates.

## Scope

**In scope**

- Rewrite `skills/osp-experiment/SKILL.md` as the full Experiment entry (remove
  the basic-content status).
- Add `skills/osp-experiment/routes/experiment-diagnostic.md` and
  `experiment-validation.md`.
- Upgrade `templates/experiment-spec.md` with the mode/freeze/protocol_source
  front-matter and the full section set.
- Add the Experiment five-signal rubric, lane map, budget, framing owner, and
  routing conditions to `skills/osp-triage/triage.md` and
  `skills/osp-triage/SKILL.md`.
- Add Experiment document tiers, review matrix, branch model, budget, freeze,
  evidence, handoff, and done-gate sections to
  `skills/osp-workflow/protocol.md`.
- Add the handoff lines to `skills/osp-bug/SKILL.md` (diagnostic cap),
  `skills/osp-algorithm/SKILL.md` (`protocol_source` reuse), and
  `skills/osp-feature/SKILL.md` (spike child).
- Update `skills/osp-help/SKILL.md`, `docs/README.md`, and TRD 01/02/05 for the
  Experiment-specific statements.
- Add `tests/test_osp_experiment_route.py`; update the Experiment assertions in
  `tests/test_osp_templates.py`.
- Pilot: one diagnostic tabletop and one validation tabletop; a real small
  experiment if a genuine question exists, otherwise record the real pilot as
  BLOCKED with the reason.

**Out of scope**

- The plugin rebuild; the other workflow sessions' WIP must land first (ADR
  follow-up).
- Structural changes to the Feature or Bug routes beyond the handoff line and
  the diagnostic cap.
- A server, database, console, terminal CLI, or background daemon.
- Hook, commit-gate, evidence-gate, or attention-ledger behavior changes.
- Production code, product dependency changes, or actual long-running/ML
  experiments.
- A digest/freeze script; the Git-commit freeze is the contract.

## Contracts

### Entry — `skills/osp-experiment/SKILL.md`

- Keep the trigger description and the "Not for ..." clause.
- Remove the "This is basic content" status block; the detailed routes now live
  in `routes/`.
- First step: `/osp-triage` records type `experiment`, mode
  (`diagnostic`/`validation`), size, decision class, attention budget, links,
  capabilities, and `--parent` when the item is a child; create `K<n>`.
- Lane selection table: "why / can we reproduce it?" → diagnostic; "is it true /
  which is better / is the algorithm valid?" → validation.
- Size route table: T-small/T-medium/T-large; Bug diagnostic child max T-medium;
  T-large validation adds a reviewer protocol design review.
- Contract summary: pre-registration, three-layer instrument evidence, run
  record, pre-registered analysis, verdict/finding, parent-covered budget.
- Boundaries: no product code, no Bug fix, no algorithm formalization, no
  self-acceptance, no new Handoff section.

### Diagnostic lane — `skills/osp-experiment/routes/experiment-diagnostic.md`

Stage table:

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | AM | `K<n>`, mode=diagnostic, parent Bug, size | intake | 0 |
| 2 | framing | engineer (r-analyst only if ambiguous) | failure signature, conditions, N, environment, what counts as a cause/signature | framing (parent Bug already confirmed) | 0 |
| 3 | protocol | engineer + AM record | N-run plan, seed/environment, instrumentation, stopping rule, budget | protocol (AM approves) | 0 |
| 4 | instrument RED→GREEN | engineer (`osp-tdd`) | signature detector, known-answer test, determinism check | commit | 0 |
| 5 | run | engineer | Run record; environment retries | run | 0 |
| 6 | measure/analyze | engineer | failure rate, conditions, correlation, minimal repro | commit | 0 |
| 7 | finding | reviewer | `cause-found` / `signature-found` / `not-reproduced` | review (evidence) | 0 |
| 8 | writeback/close | AM / reviewer | Bug Spec RED/root cause/signature, docs index, worklog | done | 0 |

Rules: default N=10, minimum 3 runs, early stop after 3 failures (the protocol
may override but must pre-register it); no cherry-picked runs; a finding that
implies a behavior change follows the Bug's scope-change → Feature child; a
T-large diagnosis re-grades the parent Bug to T-large and enters
`bug-architecture.md`; the diagnostic child adds 0 human touches.

### Validation lane — `skills/osp-experiment/routes/experiment-validation.md`

Stage table:

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | AM | `K<n>`, mode=validation, size, parent, budget | intake | 0 |
| 2 | framing | algo-designer / r-analyst + client | hypothesis, variables, metric, decision impact | framing | 1 |
| 3 | protocol + freeze | owner + client | full pre-registration; commit; `frozen_at: <commit>` | protocol + readiness | 1 |
| 4 | instrument RED→GREEN + candidate sanity | engineer (`osp-tdd`) | known-answer RED/GREEN, determinism, tiny-fixture sanity | commit | 0 |
| 5 | run | engineer | Run record; failure classification | run | 0 |
| 6 | measure | engineer | raw numbers, artifacts, `evidence.json` with hashes | commit | 0 |
| 7 | analyze | engineer / owner | pre-registered analysis, decision order, exploratory labels | commit | 0 |
| 8 | verdict | client | `adopt` / `reject` / `iterate` / `inconclusive` | verdict | 1 |
| 9 | writeback/close | AM / reviewer | parent doc, docs index, worklog; iterate → new child | done | 0 |

Rules: the full pre-registration includes hypothesis, variables, data/split,
metric/baseline, decision rule, run protocol, compute budget, analysis plan, and
instrument plan; a post-run protocol change is a new Experiment child; a
budget/timeout stop reports `incomplete` with no verdict; a standalone
experiment merges once at close, folded into the verdict/writeback; a child
experiment commits on the parent branch and never merges separately.

### Triage — `skills/osp-triage/triage.md` and `SKILL.md`

Add an Experiment section beside the Feature and Bug rubrics:

| Signal | T-small | T-medium | T-large |
|---|---|---|---|
| Verdict impact | local/reversible, no product decision | changes a reversible design choice | influences a one-way door/architecture/public contract |
| Instrument complexity | one script/fixture | multi-stage pipeline or new harness | new data collection/external system/multi-component |
| Run cost/duration | minutes, single machine | hours, repeated runs | days/GPU/multi-node/expensive external |
| Data sensitivity/volume | synthetic/public/small | internal/moderate | sensitive/large/regulated |
| Reproducibility | deterministic | stochastic, N runs manageable | environment-dependent, hard to reproduce |

Rules: any large signal → T-large; otherwise any medium signal → T-medium;
otherwise T-small; grade up when in doubt. Lane map: diagnostic →
`../osp-experiment/routes/experiment-diagnostic.md`; validation →
`../osp-experiment/routes/experiment-validation.md`; any size may use either
lane by question shape. Re-grade at intake, after protocol, after instrument
GREEN, and at child decomposition. A Bug diagnostic child cannot be T-large; a
T-large diagnosis re-grades the Bug. Algorithm/Feature/standalone experiments may
be T-large. Record `size_history` in the primary-document front-matter and the
worklog.

`SKILL.md`: the type table names `experiment` with family `evidence` and the
framing owner "by parent: Algorithm → algo-designer; Bug diagnostic → engineer;
Feature/standalone → r-analyst". The budget table shows Experiment standalone
2–3 (T-small may batch framing + protocol; T-medium/T-large 3) and child
experiments 0 extra unless the protocol envelope/scope changes. Routing
conditions add the diagnostic/validation lane choice, the Bug diagnostic cap,
the Algorithm `protocol_source` reuse, and the Feature spike child.

### Shared protocol — `skills/osp-workflow/protocol.md`

- **Experiment document tiers**: every size gets a durable Spec at
  `docs/specs/<date>-<slug>.md`; T-small may aim <=500 words and use the
  diagnostic compressed subset; T-medium/T-large use the full template. The
  Spec is never replaced by `.osp/plan.md` because the frozen pre-registration
  must be committed.
- **Experiment review matrix**: reviewer evidence check at every size
  (pre-registration commit, instrument RED/GREEN, candidate sanity, run-record
  reproducibility, analysis adherence, no cherry-picked runs, no product code);
  the AM never signs; deep code review is not part of the route, and promoting
  the instrument to a product test creates a Feature child.
- **Branch model**: a child experiment commits on the parent K's single working
  branch; a standalone experiment uses `exp/K<n>-<slug>`; an Algorithm parent
  uses `algo/K<n>-<slug>`; every branch is based on `main`/`master`. A
  standalone experiment merges once at close, folded into the verdict/writeback;
  a child experiment never merges separately.
- **Budget and handoffs**: parent gates cover child experiments; a child adds a
  protocol touch only when it changes the parent's metric, direction, threshold,
  stopping rule, budget, or scope; the child Spec records
  `protocol_source: K<parent>`. The Bug diagnostic child is capped at T-medium.
  A Feature spike child returns its result to the Feature's decision.
- **Freeze and evidence**: `frozen_at: <commit>` is written after the
  pre-registration commit and before the first run; `experiments/K<n>-<slug>/`
  holds the instrument, analysis, results, and `evidence.json`; large/sensitive
  data lives in the gitignored `.osp/experiments/K<n>/runs/` with hashes in the
  manifest.
- **Done gate**: Experiment criteria checked, frozen pre-registration, instrument
  evidence, reproducible result, verdict/finding, parent document updated, docs
  index and worklog appended; the parent closes only after every child is done.
- Remove Experiment from the "types without a route file" generic sequence.

### Template — `templates/experiment-spec.md`

Front-matter: the seven standard keys plus `mode: diagnostic | validation`,
`frozen_at: <commit> | none`, and `protocol_source: K<n> | none`. Sections:
Question/Hypothesis; Mode and parent; Variables/controls; Data and split; Metric
and baseline; Decision rule; Instrument (known-answer RED/GREEN, determinism,
candidate sanity); Protocol and stopping rule; Compute budget; Pre-registration
(frozen); Run record; Results; Analysis; Verdict/Finding; Writeback; Links. Word
budget: aim <=800; a T-small diagnostic aims <=500. `type` stays `spec`.

### Handoff lines

- `skills/osp-bug/SKILL.md`: a non-deterministic/performance Bug creates a
  diagnostic Experiment child capped at T-medium; a T-large diagnosis re-grades
  the Bug to its architecture lane. The Bug stays `blocked` until the finding
  returns.
- `skills/osp-algorithm/SKILL.md`: a child experiment records
  `protocol_source: K<parent>`; if it stays within the approved protocol
  envelope, no new human protocol touch; a change to the metric/direction/
  threshold/stopping rule/budget opens a new protocol ticket.
- `skills/osp-feature/SKILL.md`: a spike creates a validation Experiment child
  with `parent=K<feature>`; the Feature's framing covers the spike question; the
  result returns to the Feature's decision; a scope change follows the Feature's
  size/architecture path.

### Docs, TRD, help

- TRD 01: note the Experiment Spec additive front-matter keys and that a child
  Experiment is a normal work item with `parent`.
- TRD 02: amend the Experiment acceptance row for the diagnostic finding
  (reviewer-signed; the parent's acceptance is the human gate), add the
  parent-covered budget clarification, and remove the "basic Experiment"
  placeholder.
- TRD 05: add `experiments/K<n>-<slug>/` and `.osp/experiments/K<n>/runs/` to
  the layout, add the Experiment front-matter keys, and note that `experiments/`
  is excluded from the product build.
- `docs/README.md`: add the two lanes, the mode, the Git-commit freeze, the
  evidence bundle, and the budget rule.
- `skills/osp-help/SKILL.md`: replace the Experiment row's "(hypothesis/
  protocol)" with the two-lane description.

## Work breakdown

| # | Work | Concrete changes |
|---|---|---|
| 1 | Entry | `skills/osp-experiment/SKILL.md`: full entry, lane selection, size route, contract, budget, boundaries |
| 2 | Diagnostic lane | `routes/experiment-diagnostic.md`: stage table, N default, finding enum, Bug cap, scope change, T-large re-grade, AM checklist |
| 3 | Validation lane | `routes/experiment-validation.md`: stage table, pre-registration, freeze, three-layer instrument, run record, analysis, verdict, standalone merge, AM checklist |
| 4 | Triage | `skills/osp-triage/triage.md`: Experiment rubric, lane map, re-grade, upgrade/downgrade; `SKILL.md`: mode, budget, framing owner, routing conditions |
| 5 | Protocol | `skills/osp-workflow/protocol.md`: Experiment document tiers, review matrix, branch model, budget/handoffs, freeze/evidence, done gate |
| 6 | Template | `templates/experiment-spec.md`: front-matter and sections |
| 7 | Handoffs | `skills/osp-bug/SKILL.md`, `skills/osp-algorithm/SKILL.md`, `skills/osp-feature/SKILL.md` |
| 8 | Docs | `docs/README.md`, `skills/osp-help/SKILL.md`, TRD 01/02/05 |
| 9 | Tests | `tests/test_osp_experiment_route.py`; update `tests/test_osp_templates.py` |
| 10 | Pilot | Diagnostic and validation tabletop; a real small experiment if available, otherwise BLOCKED with reason |

## Acceptance criteria

- [x] `skills/osp-experiment/SKILL.md` is the full entry: no "basic content" wording, `/osp-triage` first, lane selection, size route, budget, contract, boundaries; under 110 lines.
- [x] `skills/osp-experiment/routes/experiment-diagnostic.md` contains the 8-stage table, the N default and stopping rule, the finding enum, the Bug diagnostic T-medium cap, the scope-change and T-large re-grade rules, and the AM checklist.
- [x] `skills/osp-experiment/routes/experiment-validation.md` contains the 9-stage table, the full pre-registration, the Git-commit freeze, the three-layer instrument evidence, the run record and failure classification, the decision order, the verdict enum, the iterate-new-child rule, the standalone merge rule, and the AM checklist.
- [x] `skills/osp-triage/triage.md` is titled for all rubrics, keeps the Feature and Bug sections, and adds the Experiment five-signal rubric, lane map, re-grade boundaries, upgrade/downgrade rules, and the `size_history` format.
- [x] `skills/osp-triage/SKILL.md` records the mode, shows the Experiment budget (standalone 2–3; child 0 unless the envelope/scope changes), names the framing owner by parent, and carries the diagnostic/validation, Bug cap, Algorithm `protocol_source`, and Feature spike routing conditions.
- [x] `skills/osp-workflow/protocol.md` carries the Experiment document tiers, review matrix, branch model (`algo/`, `exp/`, child-on-parent), parent-covered budget, freeze/evidence, handoffs, and done gate; the generic sequence no longer lists Experiment.
- [x] `templates/experiment-spec.md` has the additive front-matter keys and every required section; a test parses them and checks the freeze and three-layer instrument statements.
- [x] `skills/osp-bug/SKILL.md`, `skills/osp-algorithm/SKILL.md`, and `skills/osp-feature/SKILL.md` carry the diagnostic cap, `protocol_source`, and spike-child lines.
- [x] `skills/osp-help/SKILL.md` and `docs/README.md` list the two lanes, the mode, the freeze, and the evidence bundle.
- [x] TRD 01/02/05 carry the Experiment-specific amendments; unrelated TRD content is unchanged.
- [x] `uv run pytest -q` is green; `tests/test_osp_experiment_route.py` passes; no stale "basic content" or "separate Experiment design session" wording remains in `skills/`.
- [x] `python scripts/osp_docs_index.py rebuild` twice is byte-identical.
- [x] A diagnostic tabletop and a validation tabletop are recorded in this Spec; a real small experiment is recorded if one exists, otherwise the real pilot is `BLOCKED` with the reason; no fabricated data.
- [x] OBSERVING and the hook/commit/evidence gates are unchanged; the plugin is not rebuilt.

## Test plan

- `tests/test_osp_experiment_route.py`: file existence and headings; lane
  cross-references; the entry description has "Not for"; the diagnostic cap and
  the `protocol_source` strings; no "basic content"; the template front-matter
  and sections; the triage/protocol strings.
- `tests/test_osp_templates.py`: update the Experiment front-matter and section
  assertions to the new template.
- `tests/test_osp_routing.py`: no change expected; confirm the `osp-experiment`
  description still has "Not for".
- Full run: `uv run pytest -q`.
- Docs: `python scripts/osp_docs_index.py rebuild` twice, compare byte-for-byte.

## Pilot

- **Diagnostic tabletop (2026-12-03):** a hypothetical intermittent export
  failure — "after a transient CSV write retry, the order totals are counted
  twice". No board row; walkthrough: parent Bug is T-medium, the diagnostic child
  is T-small, N=10, the signature detector is proven on a seeded failure, the
  reviewer signs `signature-found` at 3/10 runs with the retry path, the Bug
  resumes RED with the deterministic signature, and the Bug's acceptance remains
  the human gate. Budget: 0 extra touches.
- **Validation tabletop (2026-12-03):** a hypothetical algorithm comparison —
  "candidate B has a lower median latency than A at the same accuracy". No board
  row; walkthrough: framing (one touch), pre-registration committed and frozen,
  known-answer + determinism + candidate sanity, 5 paired runs, median and
  per-pair deltas, decision order, client verdict `reject` because accuracy
  drops below the floor, parent Algorithm Note updated, no merge ticket.
- **Real pilot (2026-12-03):** `BLOCKED: no genuine small experiment was
  available`; the first real Experiment after merge becomes the pilot. No data
  was fabricated.

## Evidence

Implementation (2026-12-03):

- ADR commit: `12ea348` (`docs(adr): record the Experiment route structure`);
  K55 and K56 were opened.
- Spec commit: `2282bcb` (`docs(spec): add the Experiment route implementation spec`).
- Entry commit: `181c418` (`feat(experiment): make osp-experiment the full entry`).
- Lane commit: `6672433` (`feat(experiment): add the diagnostic and validation lanes`).
- Triage commit: `91c9f4d` (`feat(triage): add the Experiment rubric, mode, and budget`).
- Protocol commit: `cc4ca28` (`feat(protocol): add the Experiment document, review, branch, and done contracts`).
- Template/docs commit: `acfe61b` (`feat(templates): upgrade the Experiment Spec and docs`).
- `uv run pytest -q` -> **160 passed**.
- `tests/test_osp_experiment_route.py` -> **9 passed**;
  `tests/test_osp_templates.py` -> **4 passed** (the Experiment template test
  updated).
- Docs index: `python scripts/osp_docs_index.py rebuild` run twice with
  byte-identical output. The index embeds each document's content hash, so this
  Spec does not cite a fixed index hash (it would change with this line).
- Tabletop: both walkthroughs are recorded in the Pilot section; no board rows
  were created; no fabricated data.
- Real pilot: `BLOCKED` as above; disclosed, not fabricated.
- OBSERVING and the hook/commit/evidence gates are unchanged; the plugin was not
  rebuilt.

## Risks

- Shared files (`triage.md`, `protocol.md`, `docs/README.md`, `osp-help`) are
  being edited by parallel sessions -> re-read before each commit; keep diffs
  additive and the Feature/Bug content byte-identical where possible.
- The TRD 02 budget table may conflict with the parent-covered rule -> add a
  clarification line rather than rewriting the table.
- The template test asserts the old headings -> update only the Experiment
  assertions.
- A real experiment may not be safe or available -> tabletop only; disclose the
  gap.
- The plugin rebuild is deferred -> packaged users see the old basic entry until
  the coordinated rebuild.

## Commit split

1. `docs(adr): record the Experiment route structure` — ADR + K55.
2. `docs(spec): add the Experiment route implementation spec` — this Spec + K56.
3. `feat(experiment): make osp-experiment the full entry` — `skills/osp-experiment/SKILL.md`.
4. `feat(experiment): add the diagnostic and validation lanes` — both route files.
5. `feat(triage): add the Experiment rubric, mode, and budget` — `triage.md` + `triage/SKILL.md`.
6. `feat(protocol): add the Experiment document, review, branch, and done contracts` — `protocol.md` + the three handoff lines.
7. `feat(templates): upgrade the Experiment Spec and docs` — template + `osp-help` + `docs/README.md` + TRD 01/02/05 + tests.

## Migration safety and concurrent work

- Re-read `git status`, the board, and every target file before staging; other
  sessions may have changed them.
- Do not touch the pre-existing unrelated modifications (`.osp/contract.json`,
  `docs/trd/2026-10-27-role-management-system/conventions.md`,
  `roles/architect/SOUL.md`, untracked handoff/plan/spec files).
- Stage exactly the request files; never `git add -A`; never `--no-verify`.
- The board row is AM-owned; document commits include only the row they create or
  close.
- The plugin rebuild stays a follow-up until the other workflow sessions' WIP
  lands.
