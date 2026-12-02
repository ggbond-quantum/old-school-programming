---
id: spec-2026-12-02-workflow-phase-4-algorithm-experiment-attention-ledger
type: spec
work_item: K44
status: draft
supersedes: null
owner: r-analyst
created: 2026-12-02
---

# Spec: Workflow Phase 4 — Algorithm, Experiment, and the Global Attention Ledger

- Date: 2026-12-02
- Status: draft
- traces_to: TRD [02 Lifecycle and Stage Gates](../trd/2026-12-02-super-agent-workflow/02-lifecycle-and-gates.md),
  [03 Attention Protocol](../trd/2026-12-02-super-agent-workflow/03-attention-protocol.md),
  [05 State Layout and File Contracts](../trd/2026-12-02-super-agent-workflow/05-state-layout-and-file-contracts.md),
  [07 Metrics and Rollout](../trd/2026-12-02-super-agent-workflow/07-metrics-rollout-and-out-of-scope.md)
- Tech refs: TRD 05 file contracts

## Background

Phase 3 delivered the L1 execution substrate: briefs, Orca events, and the local
branch merge gate. Phase 4 closes the two remaining work types and the one
cross-project state file. An **Algorithm** item is a decision work item whose
primary document is an Algorithm Note; its experiments are **child work items**
that pre-register a protocol, test the instrument (RED → GREEN), run, and return
a verdict. Attention slots become **cross-project**: the three-slot limit is per
human, not per project, and lives in `~/.osp/attention.jsonl`. Files remain the
truth; the ledger stores scheduling metadata only.

## Scope

**In scope**

- An Algorithm Note template and lifecycle: problem, client-defined metric,
  baseline, candidates, pre-registered protocol, instrument TDD, results,
  verdict, propagation.
- An Experiment Spec template and lifecycle: pre-registration, instrument TDD,
  run, measure, verdict; the experiment is a child `K<n>` of the Algorithm item.
- A `scripts/osp_attention.py` global ledger: reserve / release / expire /
  status / rebuild / digest, with a lock and a project-local fallback.
- An `osp-algorithm` skill, plus attention, workflow, triage, role, and docs
  wiring.
- Type-aware done checks: an Algorithm Note must be accepted; an Experiment
  Spec's criteria must be checked; a parent waits for all children.
- Tests and a two-project dry run; no live cross-machine writes in CI.
- A manual pilot: one Algorithm item with a child Experiment, two projects
  sharing three slots, and a ledger rebuild.

**Out of scope**

- Watchdog automation, metrics collection, and cleanup (Phase 5).
- Cross-machine ledger sync; the ledger is machine-local.
- Domain algorithm research or ML experimentation; the workflow supplies the
  protocol and evidence discipline, not the domain method.
- A new server, database, console, or terminal CLI.
- Feature/Bug route details; those remain separate sessions.
- Changes to the commit, evidence, or merge gates.

## Work breakdown

| # | Work | Concrete changes |
|---|---|---|
| 1 | Algorithm Note template | `templates/algorithm-note.md`: front-matter, problem, metric, baseline, candidates, protocol, instrument TDD, results, verdict, propagation, links |
| 2 | Experiment template | `templates/experiment-spec.md`: hypothesis, data/split, metric, instrument tests, pre-registered protocol, stopping rule, budget, results, verdict, parent link |
| 3 | Global ledger | `scripts/osp_attention.py`: reserve/release/expire/status/rebuild/digest; `~/.osp/attention.jsonl`; lock; fallback to `.osp/attention.jsonl`; project-prefixed rendering |
| 4 | Algorithm skill | `skills/osp-algorithm/SKILL.md`: metric gate, protocol ticket, child experiments, instrument TDD, verdict, propagation |
| 5 | Wiring | `roles/algo-designer/role.toml` menu `AL`; `skills/osp-attention/SKILL.md` ledger commands; `skills/osp-workflow/SKILL.md` algorithm/experiment route; `skills/osp-triage/SKILL.md` child links |
| 6 | Done gates | Reuse the board `parent` rule; algorithm requires an accepted Algorithm Note; experiment requires checked Spec criteria; tests cover all three |
| 7 | Docs | `docs/README.md`: `docs/algorithms/`, Algorithm Note, experiment pre-registration, machine-local ledger; docs index includes `algorithms/` |
| 8 | Pilot | One Algorithm item with a child Experiment; two projects share three slots; ledger rebuilds |

## Contracts

### Algorithm Note

`templates/algorithm-note.md` follows the document front-matter contract:
`id / type: algorithm / work_item / status / supersedes / owner / created`.
`status` is `draft` or `accepted`; only the human accepts.

Required sections, in order:

1. **Problem** — input, output, objective, constraints.
2. **Metric** — the client-defined metric, direction, and acceptance threshold;
   the agent never invents it.
3. **Baseline** — the current method, measured value, command, data version.
4. **Candidates** — at least two approaches with trade-offs and failure modes.
5. **Protocol** — hypothesis, data, split, metric, stopping rule, compute
   budget; frozen before the run.
6. **Instrument TDD** — the evaluation/data-pipeline tests, with RED and GREEN
   evidence. The hypothesis is not the test target.
7. **Results** — exact command, data version, raw numbers, and enough detail to
   reproduce.
8. **Verdict** — adopt / reject / iterate, with evidence; a rejected hypothesis
   is a successful experiment.
9. **Propagation** — downstream Specs, ADRs, or TRDs updated or marked
   unaffected.
10. **Links** — child experiments (`K<n>`) and `blocked_by` / `informed_by`.

### Experiment child

An Experiment is a child work item:

- board row: `type=experiment`, `parent=K<algorithm>`, `primary_doc` pointing
  at its Spec;
- primary document: `templates/experiment-spec.md`, with a **Pre-registration**
  section frozen before the run;
- links: `blocked_by` the parent's protocol approval; `informed_by` the
  Algorithm Note;
- completion: checked Spec criteria, instrument RED/GREEN, a reproducible
  result, and a human verdict. The parent cannot close until every child is
  `done`.

The experiment's TDD targets the instrument, not the hypothesis. An experiment
that rejects the hypothesis passes when the instrument is trustworthy and the
protocol was followed.

### Global attention ledger

File: `~/.osp/attention.jsonl` (machine-local; only scheduling metadata).
Lock: `~/.osp/attention.lock`. Fallback: `<project>/.osp/attention.jsonl` with a
warning and a `state.md` health note; work never blocks on an unwritable home.

Event schema (TRD 03):

```json
{"ts":"...","event":"reserve|release|expire","slot_id":"s1","project_id":"proj-a","item":"K37","ticket":"D12","expires_at":"...","reason":"..."}
```

- The active slot set is the fold of events by `slot_id`: a `reserve` followed by
  `release` or `expire` is free.
- Limit: 3 active slots per human, configurable 2–5 for tests; slot ids are
  global (`s1..s3`) and reused after release.
- `reserve` requires `project_id`, `item`, `ticket`; default expiry is now + 48h;
  it refuses when full and is idempotent for the same active triple.
- `release` by slot or by project + item; idempotent; records a reason.
- `expire` sweeps reservations past `expires_at` and frees their slots.
- `status` reports limit, used, free slots, active reservations, and per-project
  counts as JSON.
- `rebuild` folds the ledger deterministically; `--scan <project-root>` also
  reconstructs reservations from open tickets in each project's inbox and
  reports overflow as queued, never silently overbooked.
- `digest` renders cross-project tickets as `project_id/D<n>` (e.g.,
  `proj-a/D12`), at most five items; ticket ids remain project-local.
- One writer per ledger; every write goes through the lock and appends one JSON
  line. No project content, prompts, or paths beyond ids.

### Done gates

The existing board behavior is reused, not reimplemented:

- a parent row cannot move to `done` while any child is not `done`;
- an algorithm row requires the Algorithm Note to be `accepted`;
- an experiment row uses the Spec criteria check;
- a child experiment is a normal work item for dispatch, commit, and merge.

## Pilot

The dry run uses two temporary projects and a temp ledger path:

- project A reserves two slots, project B reserves one; the fourth reservation
  is refused while three are active;
- releasing project A's slot lets project B reserve; no double-booking;
- `rebuild` reproduces the active set from events, and `--scan` reproduces it
  from the two inboxes with overflow queued;
- the digest renders `proj-a/D1` and `proj-b/D1` distinctly.

The manual pilot allocates its own item ids when it runs: one Algorithm item
with a child Experiment, two projects sharing three slots, and a recorded ledger
rebuild. The substrate dry run was executed in temporary projects on 2026-12-02
(Algorithm K1 + child Experiment K2; three shared slots; the fourth reservation
refused; release/re-reserve; ledger and scan rebuilds). A real domain
Algorithm+Experiment pilot remains a follow-up work item.

## Acceptance criteria

- [x] `templates/algorithm-note.md` and `templates/experiment-spec.md` exist with valid front-matter and every required section; a schema test validates both.
- [x] `scripts/osp_attention.py` implements reserve / release / expire / status / rebuild / digest with the event schema and lock; tests pass.
- [x] The slot limit is 3 by default and configurable 2–5; a two-project fixture proves shared slots, refusal at 3, idempotent release, and no double-booking.
- [x] `rebuild` reproduces the active set from ledger events; `--scan` reconstructs from project inboxes and reports overflow as queued.
- [x] An unwritable home ledger falls back to `.osp/attention.jsonl` with a warning and never blocks work; tests cover the fallback.
- [x] The digest renders project-prefixed ticket ids and at most five items.
- [x] `skills/osp-algorithm/SKILL.md` exists with valid frontmatter and covers metric gate, protocol, child experiments, instrument TDD, result, verdict, and propagation; `roles/algo-designer/role.toml` exposes an `AL` skill menu.
- [x] `skills/osp-attention/SKILL.md` documents the ledger commands and cross-project digest; `skills/osp-workflow/SKILL.md` routes algorithm/experiment work to `osp-algorithm`; `skills/osp-triage/SKILL.md` covers the child link.
- [x] Board tests prove a parent cannot close before its children, an algorithm row requires an accepted Algorithm Note, and an experiment row requires checked Spec criteria.
- [x] `docs/README.md` lists `docs/algorithms/`, the Algorithm Note, the experiment pre-registration, and the machine-local ledger; the docs index includes `algorithms/`.
- [x] `uv run pytest -q` is green; tests never write the real `~/.osp/attention.jsonl`.
- [x] The two-project dry run passes; the Algorithm+Experiment substrate pilot and ledger rebuild evidence are recorded.
- [x] The state stays in OBSERVING; no hook or gate behavior changes.

## Test plan

- `tests/test_osp_attention.py`: event schema, reserve/release/expire, quota,
  idempotency, fallback, rebuild fold, `--scan`, digest, two-project sharing.
- `tests/test_osp_templates.py`: front-matter and required headings for the
  Algorithm Note and Experiment templates.
- `tests/test_osp_board.py`: parent/child done rule, algorithm accepted status,
  experiment Spec criteria (add only what is missing).
- Skill frontmatter: direct or package test for `osp-algorithm`.
- Full run: `uv run pytest -q`.
- No live `~/.osp` writes: every test passes a temp ledger and lock path.

## Evidence (2026-12-02)

- `uv run pytest -q` → **125 passed** (109 pre-existing + 16 Phase 4 tests).
- New files: `templates/algorithm-note.md`, `templates/experiment-spec.md`,
  `scripts/osp_attention.py`, `skills/osp-algorithm/SKILL.md`.
- `tests/test_osp_attention.py` (8): reserve/release/expire/status, quota,
  idempotency, rebuild fold, scan rebuild, digest, fallback, event schema, CLI.
- `tests/test_osp_templates.py` (4) and `tests/test_osp_docs_index.py` (1):
  template front-matter/sections, skill frontmatter, `AL` menu, `algorithms/`
  indexed.
- `tests/test_osp_board.py` (+2): algorithm requires an accepted note;
  experiment requires checked Spec criteria; the parent rule was already tested.
- Substrate pilot in temporary projects: Algorithm K1 + child Experiment K2 both
  moved to `done`; project A and B reserved `s1`/`s2`/`s3`; the fourth
  reservation was refused (`slots full (3/3)`); releasing `s2` let project B
  reserve it; `status` showed 3 used (A 1, B 2); `rebuild --scan` returned the
  same three units; `digest` rendered `proj-a/D1`, `proj-a/D2`, `proj-b/D1`;
  `rebuild` from the ledger returned the same active set.
- No test writes the real `~/.osp/attention.jsonl`; every test passes a temp
  ledger path. The fallback test simulates an unwritable home.

## Risks and open questions

- Ledger concurrency: file locks differ on Windows and POSIX; the lock helper
  must be tested on both paths or degrade honestly.
- Slot semantics: the exact moment a slot is reserved and released must match
  `skills/osp-attention/SKILL.md`; one definition, no duplicate rules.
- Experiment/Algorithm boundary: the parent aggregates; children execute. The
  human owns the metric, the protocol approval, and the verdict.
- Template creep: both templates carry word budgets and schema tests; do not
  duplicate the Spec template's general gate text.
- The board `parent` rule already exists; Phase 4 must reuse it and add only the
  type-specific tests.
- Slot count 3 may prove too low in the pilot; adjust from touch data, not
  intuition.

## Write-back check

- [x] New architectural decision made? → No; TRD 03/05 already define the
      ledger contract and the child-experiment rule.
- [x] Conventions or architecture changed? → No; the command surface implements
      the existing contract.
- [x] Project structure changed? → Yes; the digest was refreshed with
      `python scripts/osp_init.py`.
