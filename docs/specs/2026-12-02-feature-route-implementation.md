---
id: spec-2026-12-02-feature-route-implementation
type: spec
work_item: K43
status: satisfied
supersedes: null
owner: r-analyst
created: 2026-12-02
---

# Spec: Feature route implementation

- Date: 2026-12-02
- Status: satisfied
- traces_to: ADR [Feature route structure](../adr/2026-12-02-feature-route-structure.md); TRD [01](../trd/2026-12-02-super-agent-workflow/01-object-model.md) / [02](../trd/2026-12-02-super-agent-workflow/02-lifecycle-and-gates.md) / [05](../trd/2026-12-02-super-agent-workflow/05-state-layout-and-file-contracts.md); Phase 2 [Spec](2026-12-02-workflow-phase-2-am-attention.md)
- Tech refs: `skills/osp-workflow/SKILL.md`, `skills/osp-triage/SKILL.md`, `scripts/osp_board.py`, `docs/README.md`

## Background

Phase 2 made `osp-workflow` the generic AM playbook, but it has no type-specific route. This Spec implements the accepted Feature route decision: one AM entry, flat route files, a T-small/T-medium agile lane, a T-large architecture lane with a mandatory full-repository scan, risk-based review, parent/child work items, and the matching file-contract updates. It must not reintroduce a server, CLI, or role server.

## Scope

**In scope**

- Rewrite `skills/osp-workflow/SKILL.md` as the AM route entry.
- Add `skills/osp-workflow/protocol.md`, `triage.md`, `routes/feature-agile.md`, `routes/feature-architecture.md`.
- Add the Feature size rubric (five signals) without forking `osp-triage`.
- Update `docs/README.md` size tiers and reading guide.
- Update the Feature-specific statements in TRD 01/02/05.
- Add `parent` to `scripts/osp_board.py`, its migration, and tests.
- Rebuild the plugin package and remove the stale server/roleloader payload.

**Out of scope**

- Architecture design, debug, and document-writing skills (separate work).
- Bug / Experiment / Architecture / Algorithm routes.
- Attention/inbox protocol and Orca dispatch.
- Hook, commit-gate, or evidence-gate behavior changes.
- Any server, database, console, or terminal CLI.

## Stage contracts

| Tier | Sequence |
|---|---|
| T-small | intake → specify (r-analyst, small Spec) → implement (engineer, TDD) → review (optional) → merge+accept (one checkpoint) → writeback/close |
| T-medium | intake → product design (PM, living PRD) → requirement analysis (r-analyst, Spec) → framing → module design (architect, living TRD + targeted scan) → implement (engineer) → review (conditional) → merge+accept → writeback/close |
| T-large | intake → product definition (PM) → requirement analysis (r-analyst, parent Spec) → framing → **full-repo scan** (architect) → architecture design (architect, ADR + TRD) → review ADR/TRD → client decision → decomposition (AM + architect, child Ks) → child delivery (agile lane) → propagation → integrated acceptance → writeback/close |

The full-repo scan is a hard gate before architecture design. It scans the repository tree, module boundaries, imports/coupling, data pipelines, schemas, entry points, tests, and existing ADRs/TRDs; it uses TopoCodology when available and a deterministic agent scan otherwise. Its output is `.osp/context/architecture-scan.md` with `file:line` evidence; key findings are cited in the ADR/TRD.

## Work breakdown

| # | Work | Concrete changes |
|---|---|---|
| 1 | Decision record | ADR `docs/adr/2026-12-02-feature-route-structure.md` accepted; K42 row |
| 2 | Entry rewrite | `skills/osp-workflow/SKILL.md`: intake → triage → route dispatch → gates → close; reference the route/protocol files; no server/CLI |
| 3 | Shared protocol | `protocol.md`: Feature document tiers, review matrix, client-requested review, commit request fields, artifact + worklog commits, AM state commits, one branch per parent, transport-specific commit execution, merge+accept, route switch, handoff |
| 4 | Size rubric | `triage.md`: five signals, grade-up default, `size_history`, four re-grade boundaries, upgrade/downgrade rules; states it supplements `osp-triage` |
| 5 | Agile lane | `routes/feature-agile.md`: T-small and T-medium tables, role order, artifacts, gates, AM per-stage checklists |
| 6 | Architecture lane | `routes/feature-architecture.md`: T-large table, scan gate, parent/child rules, decomposition, propagation, integrated acceptance |
| 7 | Board schema | `scripts/osp_board.py`: `parent` as the 8th column; legacy 7-column rows parse with empty parent; fixture tests |
| 8 | Docs/TRD | `docs/README.md` tiers and reading guide; TRD 01/02/05 Feature-specific amendments |
| 9 | Plugin | rebuild `plugin/`; verify the packaged `osp-workflow` matches the repo and contains no roleloader/server payload |
| 10 | Verification | `uv run pytest -q`; skill front-matter/reference scan; docs index rebuild; plugin payload scan |

## Acceptance criteria

- [x] `skills/osp-workflow/SKILL.md` is the AM route entry: intake → triage → route dispatch → gates → close; under 100 lines; references `protocol.md`, `triage.md`, `routes/feature-agile.md`, `routes/feature-architecture.md`; no server or terminal-CLI instruction.
- [x] `skills/osp-workflow/protocol.md` defines the Feature document tiers (T-small small Spec; T-medium living PRD + TRD + Spec; T-large living PRD + TRD + ADR + parent/child Specs), the review matrix, client-requested review, commit request fields, artifact + worklog commit timing, AM state commits, one branch per parent, transport-specific commit execution, the combined merge+accept checkpoint, route switching, and the handoff contract.
- [x] `skills/osp-workflow/triage.md` contains the five-signal size rubric, grade-up default, `size_history`, and the four re-grade boundaries; it supplements `osp-triage` and does not duplicate type/family/attention classification.
- [x] `skills/osp-workflow/routes/feature-agile.md` contains T-small and T-medium stage tables with role, artifact, gate, and human-touch columns, plus the AM per-stage checklist.
- [x] `skills/osp-workflow/routes/feature-architecture.md` contains the T-large stage table, the mandatory full-repo scan gate and its output/evidence contract, the parent/child rules, decomposition, propagation, and integrated acceptance.
- [x] `scripts/osp_board.py` supports `parent` as an 8th column; legacy 7-column rows parse with `parent=""`; `add`/`move`/`done` behavior is unchanged; board tests pass.
- [x] `docs/README.md` size tiers and reading guide reflect the Feature route: T-small small Spec; T-medium living PRD/TRD + Spec; T-large PRD/TRD/ADR + parent/child Specs.
- [x] TRD 01/02/05 carry Feature-scoped amendments: the Feature T-small primary document is a small Spec; the Feature review row allows AM evidence sign-off only for reversible skips; the kanban has `parent`. Unrelated TRD content is unchanged.
- [x] `uv run pytest -q` is green; a reference scan finds no new `roles/` vs `.osp/roles/` mix-up and no server/CLI strings in the new skill files.
- [x] The plugin package is rebuilt; `plugin/skills/osp-workflow/` matches `skills/osp-workflow/` and contains no `roleloader` or server commands.
- [x] Hook, commit-gate, evidence-gate, and OBSERVING/ARMED behavior are unchanged.

## Evidence

- Skill entry: `skills/osp-workflow/SKILL.md` (98 lines with the Phase 3 playbook); route selection, Feature review exception, and shared-contract references are present.
- Shared protocol: `protocol.md`, `triage.md`; Feature lanes: `routes/feature-agile.md`, `routes/feature-architecture.md`.
- Commits: `dc8b1b5` (ADR + Spec), `410cee1` (protocol + triage), `5f59469` (agile lane), `d09b318` (architecture lane), `5664930` (board parent), `c283591` (TRD), `ed78201` (entry + README).
- Tests: `uv run pytest -q` -> 83 passed; `tests/test_osp_board.py` -> 11 passed.
- Board: migrated to 8 columns (43 rows); K42 done; K43 done gate passed.
- Plugin: rebuilt -> 32 skills, 94 files; `plugin/skills/osp-workflow/` has the five route files; no `roleloader`/server commands.
- Docs index: rebuilt and checked (91 entries).
- Paths: role definitions in `roles/`; worklogs in `.osp/roles/`; no stale `roles/` references in the new files.
- Hook, commit gate, evidence gate unchanged; state stays OBSERVING.

## Test plan

- `tests/test_osp_board.py`: new 8-column schema, legacy 7-column fixture, `parent` round-trip, done gate on a child Spec.
- Skill checks: front-matter parse for the new files; reference scan for `protocol.md` / `triage.md` / route paths; string scan for `osp serve`, `roleloader`, `start the server`.
- Docs checks: front-matter presence; `python scripts/osp_docs_index.py rebuild` twice is byte-identical.
- Plugin check: compare `plugin/skills/osp-workflow/` with the repo skill; scan the packaged scripts for roleloader/server names.
- Full run: `uv run pytest -q`.

## Commit split

1. `docs(adr): record the Feature route structure` — ADR + K42 board row.
2. `docs(spec): add the Feature route implementation spec` — this Spec + K43 board row.
3. `feat(workflow): add the AM route entry and shared protocol` — SKILL.md + protocol.md + triage.md.
4. `feat(workflow): add the Feature agile lane` — routes/feature-agile.md.
5. `feat(workflow): add the Feature architecture lane` — routes/feature-architecture.md.
6. `feat(board): add the parent column` — osp_board.py + tests + kanban header.
7. `docs(trd): update Feature-specific document and review contracts` — docs/README.md + TRD 01/02/05.
8. `chore(plugin): rebuild the package without the server payload` — plugin payload.

## Migration safety and concurrent work

- Re-read `git status`, the last commits, and the kanban before each commit; another dialog may have changed `docs/README.md`, TRD 01/02/05, or `skills/osp-workflow/SKILL.md`.
- Keep TRD edits minimal and Feature-scoped; do not rewrite shared chapters or other route decisions.
- Do not edit `osp-triage` or `osp-attention`; `triage.md` and `protocol.md` supplement them. If a conflict forces a merge, record it in the commit message.
- The board migration is backward-compatible: 7-column rows keep working with an empty `parent`.
- The plugin rebuild must preserve user data and only replace the packaged payload; verify the packaged tree after the build.

## Write-back check

- [x] New architectural decision made? → ADR `2026-12-02-feature-route-structure.md` accepted
- [x] Conventions or architecture changed? → TRD 01/02/05 updated
- [x] Project structure changed? → refresh the digest: `python scripts/osp_init.py`

## Risks

- Concurrent dialogs editing the same skill/TRD files → small diffs, re-read before commit, manual merge.
- The `parent` column touches the board parser, renderer, and done gate → legacy fixture + round-trip tests.
- The review-optionality amendment conflicts with the Phase 2 playbook's "AM signs neither gate" → update the Feature row explicitly and cite the ADR.
- The plugin package may retain removed files if the packager does not clean the output → verify the payload tree, not just the new files.
