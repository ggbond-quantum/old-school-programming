---
id: spec-2026-12-03-bug-route-implementation
type: spec
work_item: K51
status: active
supersedes: null
owner: r-analyst
created: 2026-12-03
---

# Spec: Bug route implementation

- Date: 2026-12-03
- Status: draft
- traces_to: ADR [Bug route structure](../adr/2026-12-03-bug-route-structure.md); ADR [Five workflow split](../adr/2026-12-03-five-workflow-split.md); TRD [01](../trd/2026-12-02-super-agent-workflow/01-object-model.md) / [02](../trd/2026-12-02-super-agent-workflow/02-lifecycle-and-gates.md) / [05](../trd/2026-12-02-super-agent-workflow/05-state-layout-and-file-contracts.md); Feature route [Spec](2026-12-02-feature-route-implementation.md)
- Tech refs: `skills/osp-bug/`, `skills/osp-triage/`, `skills/osp-workflow/protocol.md`, `skills/osp-help/SKILL.md`, `templates/bug-spec.md`, `docs/README.md`

## Background

The five-workflow split made `osp-bug` a user-facing entry with an interface-only contract; it deferred the detailed stage table, role handoffs, and acceptance matrix to this session. This Spec implements the accepted Bug route: two lanes under `osp-bug/routes/`, a dual severity/size rating, a repro-first evidence contract, a Bug Spec template, Bug contracts in the shared protocol, Experiment and Feature child handoffs, and the T-large baseline/architecture lane. The Bug workflow must remain a thin sequencing layer over the existing role, commit, review, merge, and attention gates.

## Scope

**In scope**

- Rewrite `skills/osp-bug/SKILL.md` as the full Bug workflow entry (remove the interface-only status).
- Add `skills/osp-bug/routes/bug-agile.md` (T-small / T-medium) and `skills/osp-bug/routes/bug-architecture.md` (T-large).
- Add the Bug five-signal rubric to `skills/osp-triage/triage.md`; update `skills/osp-triage/SKILL.md` for the rubric reference, budget, and routing conditions.
- Add the Bug sections to `skills/osp-workflow/protocol.md`.
- Add `templates/bug-spec.md` and its reference test.
- Update `skills/osp-help/SKILL.md`, `docs/README.md`, and TRD 01/02/05 for Bug-specific statements.
- Pilot: one real T-medium Bug end-to-end and one T-small Bug through the batched checkpoint; the T-large lane is verified by a recorded tabletop walkthrough.

**Out of scope**

- Detailed Experiment and Architecture routes; their design sessions own them.
- Plugin rebuild; the other workflow sessions' WIP must land first (ADR follow-up).
- Feature route edits, including stale "loaded by osp-workflow" headers in the moved Feature files.
- Orca dispatch, attention protocol, hook, commit-gate, or evidence-gate behavior changes.
- Any server, database, console, or terminal CLI.

## Contracts

### Entry — `skills/osp-bug/SKILL.md`

- Keep the existing trigger description (defect, regression, crash, incorrect result; not new behavior/hypothesis/standalone architecture).
- Remove the "Interface only" status block; the detailed route now lives in `routes/`.
- First step: `/osp-triage` records type `bug`, severity, size, decision class, attention budget, links, capabilities, and `--parent` when the item is a child; create `K<n>`.
- Contract: repro precondition; primary Spec (T-small `.osp/plan.md`); smallest fix; regression retained; non-deterministic → Experiment child; scope change → Feature child; severity/size dual rating; shared gates.
- Size route table: T-small/T-medium → `routes/bug-agile.md`; T-large → `routes/bug-architecture.md`.
- Boundaries: no product work, no embedded experiment design, no self-acceptance, no done before review/merge/acceptance.

### Rubric — `skills/osp-triage/triage.md`

Retitle the file to **OSP Triage — Size Rubrics and Lanes**. Keep the Feature section content byte-identical; add a Bug section:

| Signal | T-small | T-medium | T-large |
|---|---|---|---|
| Deviation source | Implementation drift on one path | Contradicts PRD/TRD/contract in 1–3 modules, or a client-confirmed undocumented expectation | The design or invariant itself is wrong, or the expectation conflicts across boundaries |
| Root-cause locality | One function/module | 2–3 modules | Crosses a module boundary or an invariant |
| Blast radius | Isolated path | Shared path | Core data pipeline, persisted data, public contract |
| Fix reversibility | Code only | Interface or config change | Migration, public API/protocol, dependency/runtime |
| Reproducibility | Deterministic at unit level | Integration/environment level | Non-deterministic; needs an N-run signature |

Rules: any large signal → T-large; otherwise any medium signal → T-medium; otherwise T-small; grade up when in doubt. Re-grade at intake, after framing, after RED root cause (and after impact analysis for T-large), and at child decomposition. A child Bug cannot be T-large. Include the Q15 three-way classification (documented → Bug; client-confirmed undocumented → Bug plus writeback clarification; new capability → Feature child) and the `size_history` record format.

### Triage — `skills/osp-triage/SKILL.md`

- Step 2: "Feature and Bug use their five-signal rubrics in `triage.md`; other types use the generic size."
- Budget table: Bug T-small/T-medium 2–3; Bug T-large 3–4 (framing + optional P0 containment + decision + merge/accept).
- Routing conditions: non-deterministic Bug → Experiment child (`--parent K<bug>`, `blocked_by` the Bug); scope change → Feature child (`--parent K<bug>`, `blocked_by` the Bug's scope-change framing decision); repro precondition (recorded signature).
- Record severity in the triage worklog line alongside type/size/budget/links.

### Agile lane — `skills/osp-bug/routes/bug-agile.md`

T-small:

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | AM | `K<n>`, severity, T-small, `.osp/plan.md` metadata | intake | P0 notification |
| 2 | RED reproduce | engineer (`osp-tdd`; r-analyst internal framing) | Failing test or deterministic script with captured output | RED | No |
| 3 | fix | engineer | Code; one-line root cause in `plan.md` | commit | No |
| 4 | GREEN | engineer | Regression test plus full suite | commit | No |
| 5 | evidence review | reviewer | Worklog verdict | review | No |
| 6 | framing confirmation + merge + accept | AM + client | One combined ticket | merge+accept | Yes, once |
| 7 | writeback + close | AM / reviewer | Criteria checked, worklog, board `done` | done | No |

T-medium:

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | AM | `K<n>`, severity, T-medium | intake | No |
| 2 | framing + Spec | r-analyst + client | `docs/specs/<date>-<slug>.md` from `templates/bug-spec.md`; six framing items; at most one clarification round | framing + readiness | Yes, once |
| 3 | RED reproduce | engineer (`osp-tdd`) | Failing test or deterministic script with output | commit | No |
| 4 | fix | engineer | Code; root cause written before GREEN | commit | No |
| 5 | GREEN | engineer (`osp-tdd`) | Regression test plus full suite | commit | No |
| 6 | evidence review | reviewer | `## Review` plus worklog; deep review only for cross-module/public-interface/security/data-loss | review | No |
| 7 | merge + accept | AM + client | One combined ticket | merge+accept | Yes, once |
| 8 | writeback + close | AM / reviewer | Docs index, worklog, board `done` | done | No |

Rules: six framing items (observed, expected, expectation source, affected modules, acceptance, severity); `osp-problem-definition` only when the expectation is contested or the scope is ambiguous; strict fix scope (root-cause files, regression test, necessary writeback); adjacent defects are new Bug items linked `informed_by`; duplicates `informed_by` the canonical Bug and close with `duplicate-of K<n>`; invalid reports close with a reason and create a Feature child if a change is wanted; `osp-tdd` is the RED/GREEN instrument; `osp-build` is not used for an ordinary Bug; up to three T-small Bugs in the same subsystem may share one merge+accept checkpoint.

### Architecture lane — `skills/osp-bug/routes/bug-architecture.md`

T-large stage table:

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | AM | Parent Bug `K<n>`, T-large | intake | P0 notification |
| 2 | framing + parent Spec | r-analyst + client | Parent Bug Spec; `osp-problem-definition` only when contested | framing | Yes, once |
| 3 | impact analysis | architect | `.osp/context/scans/K<n>-impact.md`: modules, data pipelines, blast radius, `file:line` | commit | No |
| 4 | mainline baseline | architect + engineer | `## Mainline baseline` in the parent Spec: build, critical entry smoke, core pipeline golden path; if `main` is red, a containment revert/fix-forward merge without RED for the revert | commit (+P0 merge exception) | P0 containment only |
| 5 | full-repo scan | architect | `.osp/context/scans/K<n>-architecture-scan.md` plus receipt | scan | No |
| 6 | architecture design | architect | `osp-domain-modeling` / `osp-codebase-design` / `osp-architecture-design` (sole TRD writer); ADR(s) plus TRD deltas; `osp-prototype` only when a question cannot be settled on paper | commit | No |
| 7 | review ADR/TRD | reviewer | `## Review` plus worklog | review | No |
| 8 | decision | client | One-way-door ticket; ADR accepted | decision | Yes |
| 9 | decomposition | AM + architect | Child Bug Ks only (T-small/T-medium) with `parent`; parent Spec child index | commit | No |
| 10 | child delivery | each child's roles | Each child runs `bug-agile.md`; the baseline stays green after every child | per child | No |
| 11 | propagation | architect / reviewer | TRD/ADR/docs index/module map updated | commit | No |
| 12 | integrated acceptance | AM + client | Baseline green + observed behavior gone + regression retained | merge+accept | Yes |
| 13 | writeback + close | AM / reviewer | Parent done gate | done | No |

Rules: impact analysis precedes the full scan; the baseline is the minimal trunk contract and is not a new artifact type; one parent branch with sequential child commits and one merge; P0 containment is the only extra merge and counts against the 3–4 budget; new user-visible behavior is a Feature child (`parent=K<bug>`), not a child Bug; the T-large parent stays a Bug and does not switch to `osp-architecture`.

### Template — `templates/bug-spec.md`

- Front-matter: the seven standard keys plus `severity`, `size`, `size_history`.
- Sections: Background; Observed vs expected (with **Expectation source**); Impact; Reproduction (RED); Root cause; Fix scope; Regression (GREEN); Mainline baseline (T-large only); Acceptance criteria; Review; Write-back check.
- Root cause includes a `file:line` causal chain and why existing tests missed it; it is written before GREEN.
- T-small does not create a durable Spec: `.osp/plan.md` carries item/type/severity/size/route, the RED evidence, and a one-line root cause.

### Shared protocol — `skills/osp-workflow/protocol.md`

- Bug document tiers: T-small `.osp/plan.md`; T-medium/T-large Bug Spec; living PRD/TRD only when a real clarification or decision is made.
- Bug review matrix: reviewer evidence check at every tier (RED failed before, GREEN passes, the test exercises the root cause, no unrelated files); deep review mandatory for cross-module, public-interface, security, or data-loss changes; the AM never signs Bug evidence.
- Branch model: `fix/K<n>-<slug>`; T-large one parent branch; T-small batch exception (≤3 same-subsystem items, one checkpoint).
- Merge/accept: one combined ticket for every tier.
- P0 containment: revert/fix-forward merge without RED for the revert; re-landing requires RED → GREEN; review/acceptance never skipped; extra merge touch recorded.
- Handoffs: Experiment child (`parent` + `blocked_by`, Bug blocked with wake condition); Feature child (`parent`, `blocked_by` the scope-change framing decision, Bug closes after the child); derived defect as a new Bug with `informed_by`.
- Done gate: RED + GREEN + root cause + no unrelated changes; T-large also requires the baseline green and integrated acceptance.
- Remove Bug from the "types without a route file" generic sequence.

### Docs, TRD, help

- TRD 01: add `severity` to the work-item fields; note the Bug Spec variant and the child work-item types for `parent`.
- TRD 02: add the T-large baseline to the Bug acceptance row; add the P0 containment exception; update the Bug human-touch budget to T-small/T-medium 2–3 and T-large 3–4; add the Bug re-grade boundaries.
- TRD 05: add `.osp/context/scans/`; document the additive Bug Spec front-matter keys; update `parent` from "child Feature" to "child work item".
- `docs/README.md`: Bug route entry, severity axis, budget, template.
- `skills/osp-help/SKILL.md`: replace "Bug workflow interface" with the full Bug workflow entry.

## Work breakdown

| # | Work | Concrete changes |
|---|---|---|
| 1 | Bug entry | `skills/osp-bug/SKILL.md`: remove interface-only, add size route, contract, handoffs, boundaries |
| 2 | Agile lane | `skills/osp-bug/routes/bug-agile.md`: T-small/T-medium tables, rules, AM checklist |
| 3 | Architecture lane | `skills/osp-bug/routes/bug-architecture.md`: T-large table, impact/baseline/scan/decision/decomposition, AM checklist |
| 4 | Triage rubric | `skills/osp-triage/triage.md`: Bug five signals, classification, lanes, re-grade, upgrade/downgrade; `SKILL.md`: step 2, budget, routing, severity record |
| 5 | Protocol | `skills/osp-workflow/protocol.md`: Bug tiers, review, branch, batch, P0, handoffs, done gate |
| 6 | Template | `templates/bug-spec.md`: front-matter, sections, word budget |
| 7 | Docs | `skills/osp-help/SKILL.md`, `docs/README.md`, TRD 01/02/05 |
| 8 | Tests | `tests/test_osp_bug_route.py`; adjust existing routing/package assertions |
| 9 | Pilot | One T-medium Bug end-to-end, one T-small Bug batch, T-large tabletop |

## Acceptance criteria

- [x] `skills/osp-bug/SKILL.md` is the full Bug entry: no "Interface only", `/osp-triage` first, size route to both lanes, repro/primary-doc/handoff contract, boundaries; under 100 lines.
- [x] `skills/osp-bug/routes/bug-agile.md` contains T-small and T-medium stage tables with role, artifact, gate, and human columns, the scope/handoff/batch rules, and the AM checklist.
- [x] `skills/osp-bug/routes/bug-architecture.md` contains the T-large stage table, the impact-analysis gate, the mainline-baseline contract, the full-scan gate, the decision, child-only-Bug decomposition, propagation, integrated acceptance, the P0 containment rule, and the AM checklist.
- [x] `skills/osp-triage/triage.md` is titled for both rubrics, keeps the Feature section, and adds the Bug five-signal rubric, the three-way classification, the lane map, the re-grade boundaries, and the upgrade/downgrade rules.
- [x] `skills/osp-triage/SKILL.md` references both rubrics, records severity, shows the Bug budget as T-small/T-medium 2–3 and T-large 3–4, and carries the Experiment/Feature child routing conditions.
- [x] `skills/osp-workflow/protocol.md` carries the Bug document tiers, review matrix, `fix/` branch, batch rule, P0 containment, handoff table, and done gate; the generic sequence no longer lists Bug.
- [x] `templates/bug-spec.md` has the required front-matter keys and sections; a test parses them and checks the root-cause-before-GREEN and T-large baseline statements.
- [x] `skills/osp-help/SKILL.md` lists the full Bug workflow, not the interface.
- [x] TRD 01/02/05 and `docs/README.md` carry Bug-specific amendments; unrelated TRD content is unchanged.
- [x] `uv run pytest -q` is green; a reference scan finds no stale `osp-workflow/routes/bug-` paths and no server/CLI instructions in the new files (the standard prohibition line is allowed).
- [x] `python scripts/osp_docs_index.py rebuild` twice is byte-identical.
- [ ] Pilot evidence: one real T-medium Bug run end-to-end, one T-small Bug through the batched checkpoint, and a recorded T-large tabletop walkthrough; no fabricated incident.
- [x] OBSERVING and the hook/commit/evidence gates are unchanged; the plugin is not rebuilt.

## Test plan

- `tests/test_osp_bug_route.py`: file existence and front-matter; required headings; cross-references to `../../osp-workflow/protocol.md` and `../../osp-triage/triage.md`; no "Interface only"; template sections and front-matter; budget strings.
- Existing `tests/test_osp_routing.py` and `tests/test_osp_package.py`: adjust only Bug-specific assertions if they encode the interface-only text or route counts.
- Reference scan: `rg "osp-workflow/routes/bug-|Interface only" skills/` must return nothing.
- Docs: `python scripts/osp_docs_index.py rebuild` twice, compare byte-for-byte.
- Full run: `uv run pytest -q`.

## Pilot

- **T-medium:** pick a real, small defect found during implementation (for example a stale path reference or a documentation contradiction); run it through framing → RED → fix → GREEN → review → merge/accept and close it as a Bug K. Do not invent a defect.
- **T-small:** a second small Bug (or the first one re-graded) exercises the batched framing + merge/accept checkpoint.
- **T-large:** a tabletop walkthrough of a hypothetical cross-module defect covering impact analysis, baseline, scan, ADR/TRD, decision, child decomposition, and integrated acceptance; record it in this Spec's evidence.
- If no real defect is available, record the pilot as BLOCKED with the reason; the route ships with fixture evidence and the pilot becomes the first real defect after merge.

## Evidence

Implementation (2026-12-03):

- Decision and plan: ADR `8d7ae86`; board `0827bea`; Spec `61b3b15`.
- Code and docs: `a7bc72a` (entry plus agile lane), `bd5beaa` (architecture lane), `028522f` (triage rubric and budget), `620b1d4` (protocol contracts), `2e45d44` (agile branch rule), `8a5c7b1` (Bug Spec template, TRDs, README, help, tests).
- Tests: `uv run pytest -q` → **150 passed**; `tests/test_osp_bug_route.py` → **7 passed**.
- Docs index: rebuilt twice, 100 entries.
- Sizes: `osp-bug/SKILL.md` 89 lines; `bug-agile.md` 96; `bug-architecture.md` 141.
- Reference scan: no stale `osp-workflow/routes/bug-` paths; the only server/CLI mentions are the standard "No server..." prohibition lines, with no instruction to start one.
- No interface-only wording remains in `skills/`; the phrase appears only in this Spec and the test assertions.
- Digest refreshed with `python scripts/osp_init.py` (143 files, 209 commits).
- The plugin was not rebuilt (deferred per the five-workflow ADR).
- T-large tabletop recorded below; the real T-medium/T-small pilots are deferred to a session that can touch the Feature route files; K51 stays `doing` until they exist.

### T-large tabletop (2026-12-03)

Scenario: a hypothetical P1/T-large defect in the export pipeline — "after a
transient CSV write retry, the order totals are counted twice". No board row is
created; this is a walkthrough, not a fabricated incident.

| Stage | Walkthrough result |
|---|---|
| intake | AM records type bug, severity P1, size T-large; no P0 containment needed (mainline is green). |
| framing | Observed: totals double after a retry. Expected: the export is idempotent. Source: the data-pipeline contract in the TRD; the client confirms. |
| impact analysis | `.osp/context/scans/K-H-impact.md` lists `export/aggregate`, `export/writer`, and the shared `retry` helper; the pipeline is entry → aggregate → write; the blast radius is the CSV artifact and its downstream consumers. |
| baseline | `## Mainline baseline`: build, `export --dry-run` smoke, `export --fixture small` golden checksum; all three pass before the rework. |
| full scan | `.osp/context/scans/K-H-architecture-scan.md` finds the retry helper is shared by three pipelines; the coupling hotspot is recorded. |
| architecture design | ADR: introduce an idempotency key at the export boundary; the TRD updates the pipeline contract; `osp-architecture-design` is the sole TRD writer. |
| review | Reviewer checks the ADR against the scan receipt and the RED evidence. |
| decision | Client accepts the one-way export-contract change; the decision ticket records it. |
| decomposition | Child Bug A (the retry helper drops duplicate keys, T-small) and Child Bug B (the aggregate respects the key, T-medium); both carry `parent`; no child Feature. |
| child delivery | Each child runs `bug-agile.md`; the baseline is green after each child; one parent branch. |
| integrated acceptance | Export totals are correct after a forced retry; the regression test stays; the baseline is green; the client accepts. |
| budget | 3 touches (framing, decision, merge/accept); no P0 containment. |

Outcome: the route shape holds end-to-end. The untested part is the real
pipeline execution, which the dedicated pilot will cover.

## Write-back check

- [x] New architectural decision made? → ADR [2026-12-03-bug-route-structure](../adr/2026-12-03-bug-route-structure.md) accepted.
- [x] Conventions or architecture changed? → TRD 01/02/05 updated.
- [x] Project structure changed? → refresh the digest with `python scripts/osp_init.py`.

## Risks

- Shared files (`triage.md`, `protocol.md`, `docs/README.md`, `osp-help`) are being edited by parallel sessions → re-read before each commit; keep diffs additive and Feature content byte-identical.
- Retitling `triage.md` can conflict with the Feature session → change only the title and append the Bug section.
- Tests may assert the old interface-only text or skill counts → update only the Bug-specific assertions.
- The T-large pilot cannot be executed safely on demand → tabletop only; disclose the gap.
- The plugin rebuild is deferred → packaged users see the old interface until the coordinated rebuild.

## Commit split

1. `docs(adr): record the Bug route structure and clarify the five-workflow handoffs` — ADR + clarifications + K50 (done: `8d7ae86`).
2. `docs(spec): add the Bug route implementation spec` — this Spec + K51.
3. `feat(bug): make osp-bug the full entry and add the agile lane` — `SKILL.md` + `routes/bug-agile.md`.
4. `feat(bug): add the Bug architecture lane` — `routes/bug-architecture.md`.
5. `feat(triage): add the Bug rubric, budget, and routing conditions` — `osp-triage/triage.md` + `osp-triage/SKILL.md`.
6. `feat(protocol): add the Bug document, review, branch, and done contracts` — `osp-workflow/protocol.md`.
7. `feat(templates): add the Bug Spec template and update docs` — `templates/bug-spec.md` + `osp-help` + `docs/README.md` + TRD 01/02/05 + tests.

## Migration safety and concurrent work

- Re-read `git status`, the board, and every target file before staging; other sessions may have changed them.
- Do not touch the pre-existing unrelated modifications (`.osp/contract.json`, `docs/trd/2026-10-27-role-management-system/conventions.md`, `roles/architect/SOUL.md`, untracked handoff/plan/spec files).
- Stage exactly the request files; never `git add -A`; never `--no-verify`.
- The board row is AM-owned; document commits include only the row they create or close.
- The plugin rebuild stays a follow-up until the other workflow sessions' WIP lands.
