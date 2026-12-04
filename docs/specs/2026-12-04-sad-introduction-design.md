---
id: spec-2026-12-04-sad-introduction-design
type: spec
work_item: K61
status: satisfied
supersedes: null
owner: architect
created: 2026-12-04
---

# Spec: SAD Introduction — Top-Level Software Architecture Document

- Date: 2026-12-04
- Status: satisfied
- Traces to: the brainstorming decisions of 2026-12-04; [docs/README.md](../../docs/README.md);
  [archived TRD 01–07](../trd/archive/2026-12-02-super-agent-workflow/README.md)
  (migrated into the [SAD](../sad/index.md))
- Tech refs: arc42 9.1.3 template (local reference, Markdown), adapted to OSP

## Background

Architecture truth is currently distributed across TRD 01–07, the ADRs, the
README, and the scripts. A new maintainer has no single, current, versioned
document to read first. The TRD is also doing two jobs: project-level system
design and change-level technical requirements. This Spec introduces a
**Software Architecture Document (SAD)** as the top-level, living architecture
truth for the current software version, and redefines TRDs as per-change
technical requirements.

## Goals and non-goals

**Goals**

- One living SAD for the current software version, optimised for new-maintainer
  onboarding, with a reading-path index and Mermaid views.
- A clear document hierarchy: SAD (current architecture), ADR (latest
  decisions), TRD (per-change technical requirement), Spec (acceptance),
  PRD (product), Plan (sequencing).
- A maintainable update flow: architecture-relevant changes update the SAD at
  write-back; releases verify the SAD version; trivial changes do not churn it.
- A format that can grow into richer views such as DFDs without changing the
  SAD's authority or the docs pipeline.

**Non-goals**

- No generated DFD pipeline in v1; DFDs arrive later as additional views.
- No new runtime, server, database, console, or CLI.
- No change to the commit, merge, evidence, or done gates.
- No per-feature copies of PRD/TRD; no duplicate SAD in PDF/DOCX as source.

## Decisions

| # | Decision |
|---|---|
| D1 | The SAD is the **current, top-level architecture truth**, living at `docs/sad/`. It is normative for system-level architecture; it is not a `primary_doc` and does not participate in the done gate. |
| D2 | TRD 01–07 are migrated into the SAD and archived. Future TRDs are **per-change technical requirements**, one per feature/bug change, not project-level design documents. |
| D3 | The SAD uses the **arc42 9.1.3 twelve-section skeleton**, condensed for OSP, plus OSP deep-dive views (`data-and-state`, `gates`, `attention`). |
| D4 | The canonical file format is **Markdown (`.md`) + YAML + Mermaid**. arc42 is a structure, not a file format; no AsciiDoc anchors or binary source. |
| D5 | SAD front-matter keeps **type and version fields** (`type: sad`, `version`, `applies_to`). The docs index reads `type` and infers `status: living` and `id: sad:<path>` from `docs/sad/**`. |
| D6 | The SAD and software version are **0.3.1** in this change; `scripts/version.py`, `pyproject.toml`, and the plugin version move together. |
| D7 | On conflict, the **latest architecture decision wins**: the latest accepted entry in the decision log, with `supersedes` resolved to the chain tail. A SAD text edit alone is not a decision; an ADR/decision entry must come first, then the SAD is corrected. |
| D8 | SAD updates are **release-gated and write-back driven**: architecture-relevant changes update the affected views in the same work item; every release checks `applies_to` against the software version; trivial changes only confirm "no architecture change". |
| D9 | The SAD is owned by the **architect** (sole writer); the AM schedules; the reviewer checks consistency with the decision log; architecture items still use an ADR as their primary document. |

## SAD structure

```
docs/sad/
  index.md                         # type, version, applies_to, reading paths, view map
  01_introduction_and_goals.md     # goals, quality goals, stakeholders
  02_architecture_constraints.md   # local-first, file-as-truth, no server/DB/console/CLI
  03_context_and_scope.md          # human, AM, specialists, workers, Orca, Git, hosts
  04_solution_strategy.md          # file contracts, two gates, role packages, L0/L1
  05_building_block_view.md        # objects, roles, skills, scripts, docs/.osp/roles
  06_runtime_view.md               # lifecycles, dispatch/merge, attention, watchdog
  07_deployment_view.md            # plugin install, hooks, local registry, platforms
  08_crosscutting_concepts.md      # front-matter, index, worklogs, locks, failures
  09_architecture_decisions.md     # decision log + ADR index; latest-decision rule
  10_quality_requirements.md       # quality scenarios and evidence
  11_risks_and_technical_debt.md   # legacy docs, Orca drift, heuristic bypass
  12_glossary.md                   # OSP terms; links docs/CONTEXT.md when it exists
  views/
    data-and-state.md              # file/state/truth hierarchy; future DFD home
    gates.md                       # commit/merge/evidence/decision/done matrix
    attention.md                   # tickets, slots, ledger, digest
```

`views/data-and-state.md` ships in v1; `gates.md` and `attention.md` are the
second batch. A future `views/data-flow.md` uses Mermaid; a formal DFD may add
`.puml`/SVG assets, but the `.md` view stays the entry point.

## Contracts

### Minimal SAD front-matter

```yaml
---
type: sad
version: 0.3.1
applies_to: 0.3.1
---
```

No `id`, `status`, `owner`, `work_item`, or `supersedes` is hand-written.
`type: sad` is mandatory and is the only document-type field. `docs/sad/index.md`
is the entry; every SAD view carries the same type and version pair.

### Docs index and watchdog

- `scripts/osp_docs_index.py`: add `sad` to `DOC_DIRS`; for `docs/sad/**` read
  `type: sad`, infer `status: living`, `id: sad:<relative-path>`,
  `work_item: null`, and include `type`/`version`/`applies_to` in the entry.
- `scripts/osp_watchdog.py`: the front-matter check treats a SAD file as valid
  when `type: sad`, `version`, and `applies_to` are present; no `id` requirement.
- A deterministic SAD version check (dedicated `scripts/osp_sad_check.py` or a
  watchdog release check) verifies that every SAD file has `type: sad`, the same
  `version`/`applies_to`, and that the pair matches `scripts/version.py`. The
  release checklist calls it; it is not part of the per-commit gate.

### Update and review flow

1. A change that alters architecture creates/updates a **change-level TRD**
   (`docs/trd/<date>-<change>.md`) and, when a decision is made, an **ADR** or a
   decision-log entry.
2. At write-back, the architect updates the affected SAD views and the decision
   log; the SAD remains a synthesis, not a decision source.
3. At release, `version`/`applies_to` move together with the software version;
   the SAD check must pass.
4. A trivial bug fix does not edit the SAD; the release checklist records
   "no architecture change".

## Migration map

| Old TRD chapter | SAD destination |
|---|---|
| 01 Object Model | `05_building_block_view` + `08_crosscutting_concepts` |
| 02 Lifecycle and Gates | `06_runtime_view` + `views/gates` |
| 03 Attention Protocol | `06_runtime_view` + `views/attention` |
| 04 Execution and Orca | `06_runtime_view` + `07_deployment_view` |
| 05 State Layout and File Contracts | `views/data-and-state` + `08_crosscutting_concepts` |
| 06 Failure Handling and Watchdog | `06_runtime_view` + `11_risks_and_technical_debt` |
| 07 Metrics and Rollout | `01_introduction_and_goals` + `10_quality_requirements` + `11_risks` |
| TRD index | `docs/sad/index.md` |

Archive the old directory at `docs/trd/archive/2026-12-02-super-agent-workflow/`
with a `README.md` redirect. Scan and update references in `docs/README.md`,
ADRs, Specs, and skills; no broken links.

## Tooling and wiring

- `templates/sad/`: index + twelve section stubs + `views/` placeholder; add
  `sad` to the `osp-doc` skill.
- `templates/trd-change.md`: one-file change-level TRD (context, SAD views
  touched, interfaces/data, constraints, alternatives, test strategy, rollout/
  rollback, links to Spec/ADR/SAD). Archive `templates/trd/`.
- `docs/README.md`: add SAD; redefine TRD as change-level technical requirements.
- Version sources: `scripts/version.py`, `pyproject.toml`, plugin manifest and
  tests move to `0.3.1` together.
- SAD is not added to `primary_doc`, triage, the board gate, or the done gate.

## Acceptance criteria

- [x] `docs/sad/` exists with `index.md`, the twelve arc42 sections, and `views/data-and-state.md`; every file has `type: sad`, `version: 0.3.1`, and `applies_to: 0.3.1`.
- [x] The old TRD 01–07 content is migrated according to the map; no key content is lost; the old directory is archived with a redirect.
- [x] `templates/sad/`, `templates/trd-change.md`, `docs/README.md`, and the `osp-doc` skill are updated; the old `templates/trd/` is archived.
- [x] The docs index includes `sad` and infers SAD entries from `docs/sad/**` with type/version front-matter; the docs index check passes.
- [x] A deterministic SAD version check verifies a single `version`/`applies_to` across the SAD and its match with `scripts/version.py`; the release checklist references it.
- [x] `scripts/version.py`, `pyproject.toml`, and the plugin version are `0.3.1`; `uv run pytest -q` is green.
- [x] The SAD decision log records the architecture decisions with ADR links and the latest-decision rule; an ADR records the SAD-as-top-level decision.
- [x] SAD is not a `primary_doc`; no commit, merge, evidence, or done-gate behavior changes.
- [x] `docs/sad/index.md` provides reading paths that let a new maintainer answer: what the system is made of, how a change flows, and where the gates are.
- [x] A reference scan finds no broken links to the archived TRD; the digest is refreshed after the structure change.

## Evidence

- **SAD structure:** `docs/sad/` contains `index.md`, the twelve arc42 sections,
  and `views/data-and-state.md` (14 files). Every file has `type: sad`,
  `version: 0.3.1`, and `applies_to: 0.3.1`.
- **SAD check:** `python scripts/osp_sad_check.py` → `sad: OK (14 files, version
  0.3.1)`.
- **Docs index:** `python scripts/osp_docs_index.py rebuild` / `check` → `index:
  OK (126 entries)`; SAD entries infer `doc_id: sad:docs/sad/...`,
  `type: sad`, `status: living`, `work_item: null`, and carry
  `version`/`applies_to`.
- **Tests:** `.venv\Scripts\python -m pytest -q` → `176 passed`.
- **Reference scan:** no links to `docs/trd/2026-12-02-super-agent-workflow/`
  remain in docs, skills, roles, or templates; the only local link miss is the
  pre-existing `docs/handoff/2026-10-30-osp-install-blocker.md` note, outside
  this change.
- **Digest refresh:** `python scripts/osp_init.py` refreshed `.osp/context/` and
  the capability handoff.
- **Migration content check:** object model → 05/08; lifecycle and gates → 06;
  attention → 06; execution/Orca → 06/07; state and file contracts →
  views/data-and-state + 08; failure/watchdog → 06/11; metrics/rollout →
  01/10/11. The archived original remains readable for comparison.

## Risks and open questions

- Migration can lose nuance; the map and a content checklist must be reviewed.
- Link rot is likely; the reference scan is mandatory before the old TRD is archived.
- Version bump to 0.3.1 touches several sources; the existing version test must be
  updated if it hard-codes 0.2.1.
- SAD drift is the main long-term risk; the decision log and release check are
  the controls, not more prose.
- DFD generation and PDF export are deliberately later; v1 only fixes the view
  extension point.
- Concurrent sessions may edit the same docs; the SAD migration must be one
  coherent change, not a partial rename.

## Out of scope

- DFD/PlantUML generation, PDF/DOCX export, a documentation website.
- Changing the workflow, gates, roles, or skill routing.
- Retiring the old PRD/TRD legacy corpus; only the project-level TRD 01–07 is
  migrated/archived.

## Write-back check

- [x] New architectural decision made? → ADR for SAD-as-top-level and the TRD
      redefinition.
- [x] Conventions or architecture changed? → update `docs/README.md` and the
      document-type contract; refresh the docs index.
- [x] Project structure changed? → refresh the digest:
      `python scripts/osp_init.py`.
