# OSP Project Documentation

Durable project documents live here (committed). Session runtime state lives in
`.osp/` (state/ledger gitignored): `.osp/capabilities.md` is the generated native
capability handoff table, beside `.osp/state.md`, `.osp/plan.md`, and the
regenerable `.osp/context/` digests. Personal research and design inputs live in
`docs/intent/` and `docs/research/` (gitignored).

## Document types

| Type | Location | Naming | Form |
|---|---|---|---|
| SAD | `docs/sad/` | fixed (`index.md` + twelve sections + `views/`) | living directory; front-matter `type: sad`, `version`, `applies_to` |
| ADR | `docs/adr/` | `<yyyy-mm-dd>-<title>.md` | single file |
| Spec | `docs/specs/` | `<yyyy-mm-dd>-<title>.md` | single file |
| PRD | `docs/prd/` | living overview `index.md` + one `<yyyy-mm-dd>-p<n>.md` per phase + `archive/` | living overview with the functional framework, phase table, change comparison, and business flow; each phase freezes when the next opens; front-matter `type: prd` with `version`/`applies_to` on the overview and `status`/`work_item` on a phase |
| TRD | `docs/trd/` | `<yyyy-mm-dd>-p<n>-<slug>/` (standard/full) or a quick single file | change-level technical requirements, written only when a major technical route changes; only the chapters the scale tier includes; see `templates/trd/index.md` |
| Algorithm Note | `docs/algorithms/` | `<yyyy-mm-dd>-<title>.md` | single file |
| Minutes | `docs/meetings/` | `<yyyy-mm-dd>-<title>.md` | single file: roundtable record; front-matter `type: minutes`, `date`, optional `work_item` |

Titles: lowercase ASCII slugs, hyphenated. Scaffold any type with its type skill
(`osp-prd`, `osp-trd`, `osp-sad`, `osp-adr`, `osp-spec`); canonical templates live in one directory per document type under
[`templates/`](../templates/) (`templates/adr/`, `templates/spec/`,
`templates/trd/`, `templates/context/`, `templates/process/`,
`templates/sad/`, `templates/prd/`; each carries a word budget). Superseded
dated documents are archived under their type's `archive/` with a redirect
README — never mix historical and active files at the top level.

## Software Architecture Document (SAD)

The SAD at [`docs/sad/`](sad/index.md) is the current, top-level architecture
truth for this software version. It uses the arc42 twelve-section skeleton plus
OSP deep-dive views, Markdown + Mermaid, and a minimal front-matter of
`type: sad`, `version`, `applies_to`. It is a synthesis, not a decision source.

Document hierarchy:

```text
SAD (current architecture) → ADR (latest decisions) → change TRD (one per change)
  → Spec (acceptance) → PRD (product intent)
```

On conflict, the latest accepted architecture decision wins; the decision log in
[`docs/sad/09_architecture_decisions.md`](sad/09_architecture_decisions.md)
resolves `supersedes` to the chain tail, and a SAD text edit alone cannot
override a decision.

- **Architecture-relevant change:** update the affected SAD views and the
  decision log at write-back, and add a change-level TRD when the technical
  requirements are non-trivial.
- **Trivial change:** do not edit the SAD; record "no architecture change" in
  the release checklist.
- **Release check:** `python scripts/osp_sad_check.py` verifies that every SAD
  file has `type: sad`, the same `version`/`applies_to`, and that the pair
  matches the target version when the project declares one: a root `VERSION`
  file first, then `scripts/version.py`. Without either file the pair is only
  checked for internal consistency; a project without `docs/sad/` passes as not
  applicable. Then run `python scripts/osp_docs_index.py rebuild` and `check`.
- **Not a gate:** the SAD is not a `primary_doc` and does not participate in the
  commit, merge, evidence, or done gates.

### Release checklist (SAD)

1. Bump `scripts/version.py`, `pyproject.toml`, and `uv.lock` together.
2. Move `version` and `applies_to` in every `docs/sad/**.md` to the same version.
3. Run `python scripts/osp_sad_check.py`; it must print `sad: OK`.
4. Run the test suite, then `python scripts/osp_docs_index.py rebuild` and
   `check`.
5. Run `python scripts/osp_watchdog.py check --strict`.
6. Record the evidence in the release worklog; for a trivial change, record
   "no architecture change" instead of editing the SAD.

The archived project-level TRD 01–07 is at
[`docs/trd/archive/2026-12-02-super-agent-workflow/`](trd/archive/2026-12-02-super-agent-workflow/README.md).
Future TRDs are change-level: standard/full tiers are directories of chapter
files, the quick tier is a single file — the scale table lives in
[`templates/trd/index.md`](../templates/trd/index.md).

The domain glossary lives at `docs/CONTEXT.md` (template:
`templates/context/context.md`). It is a glossary, not a dated document; create it when
the first term is resolved. An **Experiment** uses the Spec type in `docs/specs/`
and is an evidence work item (a child of a Bug or Feature, or a standalone
hypothesis). It has two lanes: `diagnostic` (a cause or a
deterministic signature for a Bug) and `validation` (a pre-registered
adopt/reject/iterate verdict). Every size gets a durable Spec; the validation
lane commits the `## Pre-registration` section before the first run and records
`frozen_at: <commit>`. Evidence lives in `experiments/K<n>-<slug>/` with
`evidence.json`; large or sensitive raw data stays in
`.osp/experiments/K<n>/runs/` (gitignored). An **Algorithm Note** is a manual
decision document for algorithm work; no workflow skill owns it.

## Size tiers — right-size the process

The document-type skills own the authoritative when-to-write rules; the
tiers below summarize them.

- **T-small** (tiny Feature or bug fix): a Feature gets a small durable Spec in
  `docs/specs/<date>-<slug>.md` (canonical template, aim <=400 words); a Bug may
  use `.osp/plan.md` with the RED evidence and a one-line root cause.
  `.osp/plan.md` always mirrors the Spec's `- [ ]` criteria. Add an ADR only if a
  real architectural decision was made. No TRD by default; a quick single-file
  TRD is written only when architecture impact overflows the Spec.
- **T-medium** (a normal Feature or Bug): update the project-level living PRD;
  update the affected SAD views and decision log when architecture changes; add a
  change-level TRD (standard tier) when the technical requirements are
  non-trivial; add a Spec. A
  Bug uses `templates/spec/bug-spec.md`; a Feature uses the canonical Spec. The SAD is
  the project-level living architecture document; do not create per-feature
  copies.
- **T-large** (a Feature or Bug that changes module boundaries, data flow, or
  public contracts): update the living PRD and SAD; add a change-level TRD
  (full tier),
  ADR(s) and a parent Spec; no child Specs. The T-large refactor lane runs
  `osp-refactor` Step 1 discovery before target design; a T-large Bug adds the
  impact analysis to that discovery and records a behavior baseline
  (`osp-baseline` mode `refactor`). An **MVP** uses this tier and the full
  document set; its
  SAD is created in bootstrap mode from `templates/sad/` at the product version.
  An MVP never re-grades below T-large.

Bug severity is a separate axis from size: **P0** (red mainline/build, data loss,
security, gate offline), **P1** (wrong behavior, no workaround or high
frequency), **P2** (annoyance with a workaround). Severity drives urgency; size
drives ceremony. The Bug lanes live in `skills/osp-bug/routes/`.

Experiment sizing uses its own five signals (verdict impact, instrument
complexity, run cost/duration, data sensitivity/volume, reproducibility) with
the lanes in `skills/osp-experiment/routes/`. A Bug diagnostic child is capped
at T-medium; a T-large diagnosis re-grades the Bug to its refactor lane. A
standalone validation uses 2–3 human touches (T-small may batch framing and
protocol); a child Experiment is covered by the parent's gates and adds 0
unless it changes the parent's metric/decision rule/budget/scope.

## Read-on-demand — who reads what

Only a `SKILL.md` entry carries YAML front-matter (`name`, `description`);
`references/` and `routes/` files are bodies that start with a `#` heading.

Role packages in [roles/](../roles/) define each role's Persona / Skills /
Procedure (`SOUL.md` + `SKILL.md`); the matrix below is derived from them.
Each role's `## Skills` table names the skills it may invoke.

- Router (AM) → `.osp/kanban.md` + `.osp/inbox.jsonl` + `.osp/state.md` + the PM brief; `osp-triage` / `osp-attention` / `osp-board` / `osp-pr` / `osp-integrated-acceptance`
- Worker lead (PM) → the active PRD/Spec + the worker role packages + the item worktree; `osp-problem-definition` / `osp-prd` / `osp-spec` / `osp-feature` / `osp-bug` / `osp-experiment` / `osp-mvp` / `osp-receive-review`
- Decision lead (architect / algo-designer) → SAD + ADRs or the Algorithm Note + `docs/CONTEXT.md`
- Engineer → SAD crosscutting concepts + change TRD + the active Spec (+ `features.md` for flows); `osp-build` (full, implement-spec, TDD contract, test generation) / `osp-experiment` / `osp-wizard`
- Architect → SAD + ADRs + `docs/CONTEXT.md`; `osp-architecture` / `osp-architecture-design` / `osp-codebase-design` / `osp-adr` / `osp-trd` / `osp-sad` / `osp-refactor` / `osp-propagate`
- Algorithm designer → the Algorithm Note + the metric/baseline section; `osp-algorithm`
- Reviewer → SAD views + the active Spec's acceptance criteria + the requirement commit diff; `osp-code-review` / `osp-doc-review`

Role packages, work logs, and the board are files; there is no role server,
SQLite index, web console, or terminal CLI.

## Evidence-gate contract

Durable acceptance criteria live in the active **Spec**. While a task runs,
`.osp/plan.md` mirrors or cites them; the Stop hook reads `.osp/plan.md` only —
no hook changes needed.

### `.osp/plan.md` format (session checklist, gitignored)

```markdown
# Session checklist

- Task: <one line>
- Spec: docs/specs/<yyyy-mm-dd>-<title>.md (a Bug T-small may use .osp/plan.md)
- Stage: requirement | spec | dev | write-back

## Completion criteria (mirrored from the active Spec)

- [ ] <criterion>

## Write-back items

- [ ] ADR or decision needed? <...>
- [ ] SAD view affected? <...>
- [ ] Change TRD needed? <...>
- [ ] Structure changed? → /osp-init
```

Created and maintained by the active workflow; the Stop hook scans the `- [ ]` lines,
so keep that exact checkbox syntax. `.trae/hooks.json` calls
`scripts/osp_hook.py` by absolute path; the installer writes and verifies it.

## Commit gate (files + Git hooks)

A role writes `.osp/commit-request.json`:

```json
{
  "role": "engineer",
  "session": "docs/specs/<file>.md",
  "message": "fix: example",
  "files": ["path/a.py", "tests/test_a.py"],
  "evidence": "uv run pytest -q -> 10 passed",
  "status": "approved"
}
```

The main agent sets `status: "approved"` after review. Installed Git hooks call
`scripts/osp_commit_gate.py`:

- `pre-commit` requires an approved request, non-empty evidence, and staged files
  exactly matching `files`;
- `commit-msg` requires the message to match;
- `post-commit` archives the request under `.osp/commit-history/`.

A missing hook means the gate is offline; `python scripts/osp_install.py
--target <project>` installs and verifies the hooks.

## Work logs

Canonical ledger: `.osp/roles/<id>/worklog.jsonl`, append-only. Schema v2
(contract: [`skills/osp-workflow/osp-worklog.md`](../skills/osp-workflow/osp-worklog.md)):
`date` is a minute-stamp (`YYYY-MM-DDTHH:MM`), `role_id`/`orca_session_id`/
`worktree_id` are auto-filled by the writer, `commit` carries the artifact
commit prefix, `evidence` carries the proof, and a non-empty `decision` marks a
decision record:

```json
{"date":"YYYY-MM-DDTHH:MM","role_id":"engineer","item":"K<n>","summary":"...","files":["a"],"commit":"<hash-prefix>","evidence":"uv run pytest -q -> 243 passed","session":"docs/specs/<file>.md","spec":"docs/specs/<file>.md","orca_session_id":"","worktree_id":"","decision":null}
```

Legacy generations (`run_id`, `commit_hash`, `session_ref`, date-only `date`)
are never rewritten; consumers read both shapes through
`scripts/osp_worklog.py::normalize_record`.

Role definitions live in `roles/`; worklogs live in `.osp/roles/`. The legacy `.osp/roles.db` was removed in K81.

## Kanban

`.osp/kanban.md` is the canonical cross-session board
(`id | task | type | status | primary_doc | updated | note | parent`). Edit it
directly. `parent` links a child work item (Feature, Bug, or Experiment) to its
parent work item. A move to
`done` is allowed only when the row's primary document has every `- [ ]`
criterion checked and, for a parent row, every child is `done`; otherwise list
the missing items and leave the row unchanged. Board mutations reach git only
through the commit gate.

## Skills and hooks

`skills/osp-build/references/execution-discipline.md` carries the execution discipline;
The four type workflows (`osp-feature`, `osp-bug`, `osp-experiment`,
`osp-mvp`) are the route entry points; delivery starts with the router/PM.
`osp-architecture` and `osp-algorithm` are teaching reviews, not workflows.
The shared contracts live in `skills/osp-workflow/protocol.md` — a document
directory, not a skill ([ADR 2026-12-11](adr/2026-12-11-demote-osp-workflow-to-contract-directory.md)).
`/osp-triage` classifies a request and `/osp-attention` owns
the ticket queue, slots, and checkpoints.`/osp-triage` in dispatch mode builds a bounded brief (`scripts/osp_brief.py`) and writes Orca
events back to files (`scripts/osp_events.py`); `/osp-pr` in merge mode enforces the local
branch merge gate (`scripts/osp_merge_gate.py`). `osp-architecture` reviews
architecture diagrams and `osp-algorithm` reviews algorithm pseudocode; both
stop at advice. The other
`osp-*` skills cover documents, research, review, and role work. Every
registered `SKILL.md` is a five-section entry (Trigger / Modes / Gates / Stop /
References); its authoritative full body starts at `references/<owner>.md` and
may split by topic into further reference documents.
`skills/serena` is the optional code-intelligence advisory: with the Serena MCP
installed, query symbols and references before broad file reads; the fallback is
file reads + grep, and a missing Serena never blocks a work item.
`skills/osp-workflow/osp-extension.md` owns the declarative extension interface:
`.osp/extensions.json` registers future software-engineering disciplines with
stages, checks, document requirements, and an optional skill; the plan opts in
with `Extensions:`, and `scripts/osp_extension.py check` validates it.
`scripts/osp_hook.py` handles SessionStart,
PreToolUse, PostToolUse, and Stop without a server import. OBSERVING/ARMED,
reason codes, boundary/deps/hash checks, and the evidence gate are unchanged.
External events enter through `scripts/osp_trigger.py ingest` into
`.osp/triggers.jsonl`; the fast path routes `worker | am | ticket | drop`, and
the route lead drains `am/ticket` triggers at SessionStart, dispatch, and
checkpoints. A thread groups events for one work item or external PR/IM topic;
the route lead includes
the latest thread events in the bounded brief.

`/osp-status` in help mode is a static, user-invoked beginner guide to the four workflows and two teaching reviews; use
`/osp-status` for state and `/osp-why` for explanations; `/osp-why` also
answers term or concept questions from `docs/CONTEXT.md` and proposes a
glossary delta when a term is missing.

The four user-facing workflows are `osp-feature`, `osp-bug`, `osp-experiment`,
and `osp-mvp`;
the shared contracts live in `skills/osp-workflow/` (not a skill). The Feature routes live in
`skills/osp-feature/routes/feature-agile.md` and `feature-refactor.md`; the
Bug routes live in `skills/osp-bug/routes/bug-agile.md` and
`bug-refactor.md`; the Experiment routes live in
`skills/osp-experiment/routes/experiment-diagnostic.md` and
`experiment-validation.md`; the MVP route
lives in `skills/osp-mvp/routes/mvp-greenfield.md`; shared gates live in
`osp-workflow/protocol.md`, teaching rules (brief style, re-pitch, checkpoint
explanations) in `osp-workflow/teaching.md`, and
the size rubrics in `osp-triage/triage.md`. The T-large Feature/Bug refactor
lane runs a full-repository scan before target design; the MVP lane runs a
greenfield recon instead. `osp-architecture` and `osp-algorithm` are teaching
reviews, not work items: they critique a diagram or pseudocode and return
advice; they have no stage table, no work item, and no code merge.
Every client gate (framing, MVP scope, architecture one-way door, acceptance)
opens its ticket only after a plain-language brief is written into the ADR or
the primary document
([ADR: decision-support and teaching layer](adr/2026-12-03-decision-support-and-teaching-layer.md)),
and `osp-why` carries the re-pitch protocol.

The problem-definition stage runs before the Feature PRD/Spec:
`osp-problem-definition` runs three steps: `osp-brainstorming` (the six
dimensions), `osp-grill` (bounded rounds with recommendations), and
`osp-repeat` (restate the picture with a real usage scenario and confirm it); the PM uses
the shared `docs/research/<date>-<theme>/` note. The grill is the framing gate:
one round is one framing ticket and one touch, with at most four questions.

The roundtable (`osp-party-mode`) is a moderated 2–4 role debate. Its trigger
contract lives in `osp-workflow/roundtable.md`: at two moments — requirement
conflict in framing and a T-large option comparison — the route lead must
propose convening one; the user decides. It is never a gate
and never opens an attention ticket. Claims carry evidence or are marked as
opinion; only evidence-backed decisions enter the closing table. A session can
leave minutes under `docs/meetings/` (template `templates/process/minutes.md`), and its
conclusions reach an ADR only through the route-lead handoff to the owning writer skill
([ADR: roundtable and minutes](adr/2026-12-05-roundtable-and-minutes.md)).

The architecture design stage uses `osp-codebase-design`, `osp-domain-modeling`,
and `osp-architecture-design`; `osp-prd` phase behavior and `osp-prototype`
complete the stage. `osp-architecture` is a teaching review of diagrams, not a
design stage. The architect is the sole
SAD/change-TRD writer and merges each skill's delta; `docs/CONTEXT.md` holds the
domain glossary.

The T-large refactor lane adds `osp-refactor` discovery and execution,
`osp-baseline` mode `refactor`, `osp-doc-review`, `osp-bug-framing`,
`osp-propagate`, and `osp-integrated-acceptance`. The lane writes per-K scan
artifacts under `.osp/context/scans/`, a change-level TRD, ADR(s) with the
plain-language summary, and SAD view deltas; structural batches execute on the
parent branch, the Feature/Bug behavior or fix lands as the final batch, and
propagation updates the SAD views/decision log and rebuilds the docs index.

The refactor method is not a work type: there is no `refactor` type, no `RF`
menu, and no standalone refactor item. `osp-refactor` provides the behavior
baseline, target design, expand/migrate/contract batches, and the refactor lens
used inside the T-large Feature and Bug lanes.

The MVP workflow is the delivery type for a first product from an empty
repository: type `mvp`, entry `osp-mvp`, menu `MV`, one route
(`mvp-greenfield` for T-large only), and four client gates (framing, MVP scope,
architecture one-way doors, integrated acceptance plus merge). It produces a
living PRD, a living SAD at `0.1.0`, a full change TRD, ADR(s) with the
plain-language summary, and a parent Spec; the parent branch is
`mvp/K<n>-<slug>`; the route runs a greenfield recon inline,
`osp-codebase-design` in blank-slate mode,
`osp-architecture-design` in bootstrap mode, and `osp-integrated-acceptance` in
`mvp` mode. Its route produces one foundation child plus two to five vertical
slices (six at most) with the foundation acceptance criteria inline. Entry
requires `.osp/`, no runnable product code, and no accepted product SAD;
boundary cases route to Feature, Bug, or Architecture.

The implementation stage uses `osp-build` for one Spec/change or a ticket
frontier; its core loop is test-driven development (red → green, one vertical
slice at a time), and test generation is a mode of the same skill. `osp-wizard`
covers human-only steps. Implementation stops at `built`/`review`; merge and
acceptance are separate gates.

Review uses `osp-code-review` (Standards/Structure lenses, quick/thorough,
Blocker/High/Medium/Low) and `osp-receive-review`; T-large design review uses
`osp-doc-review` before the decision and after propagation. `osp-pr` opens one
stage PR per parent K from the working branch to `main`/`master` as a review
artifact (a local package in L0, a hosted PR in L1); the router first-passes it and
escalates one-way doors. The merge itself stays local. Commits use Conventional
Commits in English; message lint is reserved in `osp_commit_gate`.

## Execution transport — L1 and L0

**L1** dispatches the Orca handoff chain: the router hands the item to
the PM bot, and the PM hands stages to specialist bots (or Orca workers). A
delivery item has **one branch and one worktree** created with
`orca worktree create`; every delivery worker uses that worktree serially. The
per-role session child branch is retired; the work-item branch merges to
`main` once at close. The client's working directory is recorded in
`.osp/plan.md` before triage; worktree placement follows Orca's own project
settings and the `orca worktree create` receipt. The brief is bounded to the
role package, the primary document, the last five worklog records, and an
optional `.osp/context/` excerpt. The route lead records `worker-start`,
`worker-done`, `ask`, `escalation`, and `merge` in `.osp/`; Orca history is
reference only. **L0** runs the same protocol sequentially without Orca
(sub-agent or the same agent) and records the degradation. Merge is always a
local branch: router first pass, mandatory human ticket, `--no-ff` merge; there
is no PR-hosted merge path and no auto-merge. A stage PR is a review artifact,
not a merge path. All merges are serialized through the router; before a merge
ticket, the candidate refreshes onto the current integration head and re-runs
its verification. A stale base re-runs the first pass. Refresh is merge-forward,
not rebase. Same-file or same-module work items serialize; a T-small Bug batch
merges one branch at a time and same-file Bugs do not share a checkpoint.

## Global attention ledger

The three-slot attention limit is per human, not per project:
`~/.osp/attention.jsonl` stores `reserve` / `release` / `expire` events
(`scripts/osp_attention.py`). It is machine-local scheduling metadata; project
content stays in each `.osp/`. `reserve` refuses at the limit and queues the
item; `expire` frees past-due slots; `rebuild --scan <project-root>` reconstructs
the active set from project inboxes and reports overflow as queued; `digest`
renders `project/D<n>` references. If the home ledger is unwritable, the script
falls back to `.osp/attention.jsonl` with a warning and work continues.

## Watchdog, weekly review, and cleanup

The watchdog is a route-lead duty, not a daemon: run it before dispatch, at every
checkpoint, and on session start. `scripts/osp_watchdog.py check` verifies the
Git hooks, docs index, front-matter, board, attention queue, a gate-bypass
heuristic, and the worktree; it writes one `Health` row and derives the circuit:
`normal`, `degraded` (finish in flight, start no new dispatch), or `frozen`
(P0 and human work only). `--repair` rebuilds only the docs index;
`--record-failures` appends `.osp/failures.jsonl` with the failure class,
owner, and first response. The same check is the external runner's entry point:
an Orca automation or OS scheduler may run
`scripts/osp_watchdog.py check --json --strict` every 30–60 minutes; OSP adds
no daemon.

`scripts/osp_metrics.py weekly` reports attention, flow, and quality counts and
the three retro prompts; the monthly review picks one process change.
`scripts/osp_cleanup.py` removes only generated legacy paths
(`.osp/context/graphs/`, `.osp/context/metrics/`, `build/`, `plugin/`, old
server logs and screenshots), never docs, roles, worklogs, the board, or the
inbox; the frozen `roles.db` needs `--include-frozen-db`. Rebuild and reinstall
the plugin with `python scripts/osp_package.py --install`.

## Bootstrap contract (Phase 3)

`/osp-init` in bootstrap mode (or `python scripts/osp_bootstrap.py`) distills repo setup
into `.osp/bootstrap/contract.md`: install steps (recorded only — side-effectful,
never auto-run) and verify steps (really executed, real exit codes). Freshness
evidence is append-only in `.osp/bootstrap/trajectory.jsonl` (gitignored).
Failed verifies enter an agent-driven repair loop — budget 5 attempts, then
BLOCKED escalation. L0 boundary: line-scan only — no AST, no container isolation.

## Module analysis (external, since 2026-12-01)

Import-graph decomposition and partition evaluation are no longer part of OSP.
The standalone TopoCodology project (`pip install -e .` from its checkout)
provides `topo graph` and `topo eval`. OSP consumes it only through the CLI and
JSON; see ADR [2026-12-01-module-analysis-split](adr/2026-12-01-module-analysis-split.md).
The old `.osp/context/graphs/` and `metrics/` outputs remain as legacy files.

## Runtime retirement

The FastAPI server, SQLite index, `/api/*`, `osp` CLI, `roleloader.mjs`, web
console, and Windows runtime installer were removed on 2026-12-01. See ADR
[2026-12-01-remove-runtime-cli](adr/2026-12-01-remove-runtime-cli.md). The
historical PRD/TRD archived under
`docs/prd/archive/2026-10-27-role-management-system/` and
`docs/trd/archive/2026-10-27-role-management-system/` document the retired
runtime; roles, work logs, gates, documents, and the board remain current.
