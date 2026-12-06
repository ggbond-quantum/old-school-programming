---
id: trd-2026-12-06-mvp-workflow
type: trd
work_item: K71
status: accepted
supersedes: null
owner: architect
created: 2026-12-06
---

# Change TRD — MVP workflow

- Date: 2026-12-06
- Work item: K71
- Related Spec:
  [2026-12-06-mvp-workflow-design.md](../specs/2026-12-06-mvp-workflow-design.md)
- Related ADR(s):
  [2026-12-06-mvp-as-seventh-workflow.md](../adr/2026-12-06-mvp-as-seventh-workflow.md)

## Context

The six existing workflows assume an existing codebase. This change adds the
seventh type `mvp`: design a first product and its first SAD from an empty
repository, then deliver a demonstrable MVP. It reuses the T-large evidence
chain, the Feature child-delivery machinery, and the canonical PRD/SAD/TRD/ADR
templates; it adds one skill, one route, and four modes on existing skills.

## SAD views touched

| SAD view | What changes | Why |
|---|---|---|
| `01_introduction_and_goals` | Adds the seventh type and the MVP row | The type portfolio changes. |
| `03_context_and_scope` | Scope says seven work types | The system scope changes. |
| `05_building_block_view` | Type workflows include `osp-mvp`; SAD check description | The skill and script portfolios change. |
| `06_runtime_view` | Seventh lifecycle, acceptance row, touch budget, T-large lane note | The runtime gains a greenfield path. |
| `09_architecture_decisions` | New decision-log entry and ADR index row | The ADR is the decision source. |
| `12_glossary` | Seven work types; delivery family includes MVP | The vocabulary changes. |

## Interfaces and data

- **New skill:** `osp-mvp` with `routes/mvp-greenfield.md` (sixteen stages).
- **New modes:** `osp-architecture-scan` `greenfield`; `osp-codebase-design`
  blank-slate; `osp-architecture-design` bootstrap;
  `osp-integrated-acceptance` `mvp`.
- **Decomposition:** `osp-decompose` allows the mandatory foundation child
  under an MVP parent, then two to five vertical slices (six children maximum).
- **Triage:** type `mvp`, entry checks, routing row, four-touch budget, `MV`
  menu in `roles/am/role.toml`.
- **Scripts:** `osp_sad_check.py` reads a root `VERSION` file before
  `scripts/version.py`; `osp_board.py` accepts `--type mvp`.
- **Documents:** living PRD, living SAD at `0.1.0`, full change TRD, ADR(s),
  parent/child Specs, `docs/CONTEXT.md`; no new document type.
- **Compatibility:** no server, database, console, terminal CLI, worktree, or
  PR path; the six existing routes keep their behaviour.

## Constraints

- Entry only when `.osp/` exists, no runnable product code exists, and no
  accepted product SAD exists.
- Always T-large; four client gates (G1 framing, G2 scope, G3 architecture,
  G4 acceptance+merge); no MVP size rubric.
- One parent branch, sequential child commits, one merge; foundation child
  first.
- SAD/PRD `version` and `applies_to` match the root `VERSION` (`0.1.0`).

## Test strategy

- New `tests/test_osp_mvp_route.py`: entry boundary, sixteen stages, four
  gates, decomposition limits, foundation contract, done definition.
- Update `tests/test_osp_help.py` and the six-workflow assertions in
  `tests/test_osp_refactor_route.py` to seven.
- New `osp_sad_check` tests for the root `VERSION` precedence; a new board test
  for `--type mvp` and the parent/child done gate.
- Full suite, docs index check, and SAD check stay green.

## Rollout and rollback

The change is additive: new skill, new route, modes, and text updates. Rollback
is a revert of the change commits; no data migration, no persisted-state format
change, and no dependency change. The separate `refactor` TYPES omission is a
Bug, not part of this change.

## Risks

- The route is long (sixteen stages) and could feel heavy; the MVP scope gate
  keeps the product minimal, not the documents.
- A foundation child can hide feature work; the route caps it at the walking
  skeleton and requires the hello-world entry point only.
- The version fallback could mask a missing root `VERSION`; the check and the
  acceptance evidence record which source was used.
