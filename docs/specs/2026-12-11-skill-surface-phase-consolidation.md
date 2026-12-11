---
id: spec-2026-12-11-skill-surface-phase-consolidation
type: spec
work_item: K103
status: satisfied
supersedes: null
owner: architect
created: 2026-12-11
---

# Refactor Spec: Consolidate the skill surface by software-engineering phase

- Date: 2026-12-11
- Status: satisfied
- Related ADR(s): [ADR 2026-12-11 skill surface phase consolidation](../adr/2026-12-11-skill-surface-phase-consolidation.md)
- Related change TRD: none — the change moves skill registration, prose, and paths, not a code module.

## Goal and non-goals

**Goal.** Reduce the registered skill surface from 59 to 29 by merging 26 support
skills into the owner that already runs that phase, demoting 4 internal
mechanics into the shared-contract directory, and keeping the `serena`
code-intelligence skill.
Every public command, trigger, gate, and output stays the same. The seam is the
skill-registration boundary: `skills/<owner>/SKILL.md` becomes a thin phase
entry, and the absorbed body moves unchanged into `references/`.

**Non-goals.** No behavior change, gate weakening, new work type, role change,
host-install change, or prose rewrite. Content-level slimming (word budgets,
deletion tests, example extraction) is discussed after this refactor and is out
of scope here.

## Behavior contract

1. **Public commands unchanged.** The seven work types (`osp-feature`,
   `osp-bug`, `osp-refactor`, `osp-experiment`, `osp-architecture`,
   `osp-algorithm`, `osp-mvp`) and the 21 other retained skill names keep their
   names and triggers. No retained skill is renamed; no new skill name appears.
2. **Every old trigger remains reachable.** Each owner description contains the
   trigger words of every skill it absorbs; the routing matrix below must pass
   31/31 before and after.
3. **No normative text loss.** For each absorbed skill, its `SKILL.md` body lands
   unchanged in the owner's `references/<mode>.md`; the owner's mode table points
   to it. No rule gains a second owner.
4. **Gates unchanged.** `pytest`, the docs index check, the SAD check, the
   watchdog check, and the packaging manifest continue to pass with the same
   meaning. Hook messages and generated prompts may change only to the new owner
   path.
5. **Routing matrix (baseline and acceptance).**

| # | User utterance | Expected skill |
|---|---|---|
| 1 | help me define the problem | osp-problem-definition |
| 2 | run a pre-mortem on this PRD | osp-problem-definition (critique mode) |
| 3 | write or revise the PRD | osp-prd |
| 4 | spec the UX flows | osp-prd (ux mode) |
| 5 | turn this PRD into epics and stories | osp-decompose |
| 6 | add or change a feature | osp-feature |
| 7 | build an MVP from an empty repo | osp-mvp |
| 8 | run an experiment | osp-experiment |
| 9 | triage this request | osp-triage |
| 10 | dispatch this approved item | osp-triage (dispatch mode) |
| 11 | show the board or run sprint planning | osp-board |
| 12 | open a PR or merge this branch | osp-pr |
| 13 | write, sync, or review the durable docs | osp-doc |
| 14 | initialize OSP, refresh context, or customize a role | osp-init |
| 15 | switch to ARMED | osp-arm |
| 16 | show status or how to use OSP | osp-status |
| 17 | explain a block or what the AI just did | osp-why |
| 18 | correct course mid-execution | osp-correct-course |
| 19 | run a retrospective | osp-retrospective |
| 20 | run party mode | osp-party-mode |
| 21 | generate a wizard for a manual step | osp-wizard |
| 22 | make or scan an architecture decision | osp-architecture |
| 23 | design a deep module, model the domain, or prototype | osp-codebase-design |
| 24 | build this spec or implement the task graph | osp-build |
| 25 | restructure code without behavior change | osp-refactor |
| 26 | design or compare an algorithm | osp-algorithm |
| 27 | fix this bug or frame this defect | osp-bug |
| 28 | review this code or respond to review | osp-code-review |
| 29 | record a baseline or run integrated acceptance | osp-integrated-acceptance |
| 30 | run TDD or generate e2e tests | osp-tdd |
| 31 | query symbols before reading whole files | serena |

## Current inventory

- 59 registered `SKILL.md` files and 60 directories; `skills/osp-workflow/` is
  already a contract directory (`protocol.md`, `teaching.md`,
  `roundtable.md`, `README.md`) with no `SKILL.md`.
- Frontmatter descriptions: 18,711 characters total (about 4.7k tokens).
- `skills/osp-*` path references: at least 719 occurrences across 80 files
  (the search guard stopped the scan; treat as a lower bound). The high-density
  files are `roles/*/SKILL.md`, `roles/*/role.toml`, `rules/osp-core.md`,
  `hooks/`, `scripts/`, `README.md`, `docs/`, and `tests/`.
- `serena` is referenced in 22 files, including `skills/osp-build`,
  `skills/osp-triage`, `skills/osp-refactor`, and `roles/engineer/SKILL.md`.
- Tests pin skill paths directly: `test_osp_architecture_lane`,
  `test_osp_bug_route`, `test_osp_refactor_route`, `test_osp_mvp_route`,
  `test_osp_feature_route`, `test_osp_help`, `test_osp_trigger`,
  `test_osp_super_agent_layer`, `test_osp_extension`, `test_osp_worklog`,
  `test_osp_serena_skill`.
- Friction: 26 support skills exist to be loaded by a stage or work type and
  rarely carry a direct user trigger; their descriptions compete with the seven
  work types at selection time.

## Target structure

```text
skills/<owner>/
  SKILL.md              # <= 120 lines: trigger, modes, gates, stop, references
  references/<mode>.md  # absorbed body, moved unchanged
  routes/               # kept where a work type already owns route files

skills/osp-workflow/    # shared contracts, not registered:
  protocol.md teaching.md roundtable.md
  attention.md watchdog.md worklog.md extension.md README.md
```

### Owner map (29 registered)

| Phase | Owner | Absorbs (registration removed) |
|---|---|---|
| Requirements & product | osp-problem-definition | grill, brainstorming, deep-recon, advanced-elicitation |
| Requirements & product | osp-prd | product-brief, prfaq, ux |
| Requirements & product | osp-decompose | create-epics-and-stories |
| Requirements & product | osp-feature | — |
| Requirements & product | osp-mvp | — |
| Process & team | osp-triage | dispatch |
| Process & team | osp-board | sprint-planning |
| Process & team | osp-pr | merge |
| Process & team | osp-doc | propagate, doc-review |
| Process & team | osp-init | bootstrap, project-context, customize |
| Process & team | osp-status | help |
| Process & team | osp-why | — |
| Process & team | osp-arm | — |
| Process & team | osp-correct-course | — |
| Process & team | osp-retrospective | — |
| Process & team | osp-party-mode | — |
| Process & team | osp-wizard | — |
| Design & refactoring | osp-architecture | architecture-design, architecture-scan |
| Design & refactoring | osp-codebase-design | domain-modeling, prototype |
| Design & refactoring | osp-build | implement-spec |
| Design & refactoring | osp-refactor | — |
| Design & refactoring | osp-algorithm | — |
| Design & refactoring | old-school-programming | — |
| Design & refactoring | serena | — (optional code-intelligence skill) |
| Testing & quality | osp-bug | bug-framing |
| Testing & quality | osp-code-review | receive-review |
| Testing & quality | osp-integrated-acceptance | baseline |
| Testing & quality | osp-tdd | qa-generate-e2e-tests |
| Testing & quality | osp-experiment | — |

Internal contracts (not registered): `attention`, `watchdog`, `worklog`,
`extension` move into `skills/osp-workflow/`. Kept: `serena` remains the
optional code-intelligence skill; its references stay valid and the fallback is
file reads + grep.

## Batch plan

| Batch | Kind | Change | Baseline check | Rollback |
|---|---|---|---|---|
| B0 | baseline | Write the ADR and this Spec; record the routing matrix, description count, suite, docs index, SAD check | all commands green; 59 skills | revert the docs |
| B1 | expand | Create each owner's `references/<mode>.md` from the absorbed body; add the mode table and a ≤120-line entry; add the phase label to descriptions; old directories stay | old tests green; matrix unchanged; both old and new triggers resolve | delete the new `references/` and revert descriptions |
| B2 | migrate | Update `roles/*/SKILL.md` + `role.toml`, `rules/osp-core.md`, `hooks/`, `scripts/` (hook text, package prompts, worklog path), `README.md`, `docs/`, and path-pinning tests to the owner paths | `pytest`; docs index; no `skills/<removed>/` outside archives | revert the batch commit |
| B3 | contract | Delete the 30 removed skill directories (26 merged + 4 internal); update `skills/osp-workflow/README.md`; keep `serena` and its test | exactly 29 `SKILL.md`; packaging lists 29; matrix 31/31 | restore the directories from the B2 commit |
| B4 | verify | Run the full suite, docs index rebuild/check, SAD check, watchdog, package build/install dry-run, and the matrix | all green; description count ≤ 12,500 characters (K104 tightens to ≤ 9,500) | revert to B2 |
| B5 | write-back | SAD 05/09/12, decision log, README counts, kanban row, `.osp/plan.md` | docs index check and SAD check | revert the docs commit |

Expand-contract is mandatory: the skill surface is a multi-caller seam
(roles, hooks, scripts, tests, docs). No batch may leave both old and new
directories registered for more than one commit.

## Baseline evidence

Recorded at B0 in the worklog:

```bash
python -m pytest
python scripts/osp_docs_index.py rebuild
python scripts/osp_docs_index.py check
python scripts/osp_sad_check.py
python scripts/osp_watchdog.py check --strict
```

Plus: the 31-row routing matrix, the 18,711-character description count, the
59-skill count, and the lower-bound path-reference grep. A red baseline blocks
B1. After B3 the 29 retained descriptions total 12,040 characters; K104 owns
the per-skill word budget and the ≤ 9,500 total.

## Acceptance criteria

- [x] Exactly 29 registered `SKILL.md` files; 4 internal contracts; `serena`
      present as the optional code-intelligence skill.
- [x] The seven work-type names and triggers are unchanged; the routing matrix
      passes 31/31.
- [x] Every absorbed skill has a reachable `references/<mode>.md`; no normative
      text is lost; no rule has two owners.
- [x] No `skills/<removed>/` reference remains outside archives in `roles/`,
      `rules/`, `hooks/`, `scripts/`, `README.md`, `docs/`, or `tests/`.
- [x] `pytest`, docs index rebuild/check, SAD check, and watchdog are green; the
      package manifest lists 29 skills.
- [x] Descriptions total ≤ 12,500 characters for this refactor; K104 tightens the
      per-skill budget to ≤ 40 words and the total to ≤ 9,500. Every entry `SKILL.md` is ≤ 120
      lines.
- [x] The diff is structural only: no behavior change, no new dependency, no
      gate weakened.

## Verification result (2026-12-11)

- Registered skills: 29 (`skills/*/SKILL.md`); 4 internal contracts in
  `skills/osp-workflow/`; `serena` kept as the optional code-intelligence skill.
- Removed: 30 directories (26 merged owners' absorbed skills + 4 internal
  mechanics); every removed body is reachable under `references/` or the
  contract directory.
- Routing surface test: `tests/test_osp_skill_surface.py` checks the 29 names,
  the phase labels, the absorbed triggers, the merged-reference files, and the
  contracts (6 tests).
- Full suite: `419 passed, 2 skipped`.
- Docs index: `index: OK (206 entries)`. SAD: `sad: OK (15 files, version 0.4.2)`.
- Description total: 12,040 characters (from 18,711).

## Review and write-back

Reviewer verdict and worklog path go in the K103 worklog. New decision → the
ADR above; architecture surface → SAD 05/09/12 and the decision log; docs index
rebuild; `plugin/` regenerated only after the source changes pass.

## Out of scope

- Prose slimming beyond the 120-line entry budget (dedup already done by K86;
  word budgets, deletion tests, and example extraction are the next discussion).
- Any behavior change, new gate, new work type, role change, or host-install
  change.
