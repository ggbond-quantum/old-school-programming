---
id: spec-2026-12-11-role-surface-slimming
type: spec
work_item: K106
status: satisfied
supersedes: null
owner: am
created: 2026-12-11
---

# Refactor Spec: Slim the role surface to eight roles

- Date: 2026-12-11
- Status: satisfied
- Related ADR(s): none — the role contract and delivery chain stay; this removes
  three optional roles.
- Related change TRD: none.

## Goal and non-goals

**Goal.** Reduce `roles/` from 11 packages to 8 by removing `b-analyst`,
`ux-designer`, and `dev` (client decision). Keep the delivery chain
(`am → pm → engineer → reviewer`), the decision leads (`architect`,
`algo-designer`), and the two specialists `ui-designer` and `builder`.

**Non-goals.** No change to the delivery chain, decision routes, gates, skills,
or the remaining roles' duties. No new role, no role-id rename, and no change to
`osp-customize` or the `builder` role-package contract.

## Behavior contract

1. **Delivery chain unchanged.** `am` triages and routes; `pm` owns the
   requirement, specialist chain, review loop, commit batch, and done signal;
   `engineer` implements TDD-first; `reviewer` gives the independent verdict.
2. **Decision leads unchanged.** `architect` and `algo-designer` keep their
   routes and gates.
3. **Absorption is explicit.** `b-analyst` duties are already in
   `osp-problem-definition`, `osp-prd`, and `osp-init` (run by the PM); the
   `ux-designer` duties are the `ux` mode of `osp-prd` (run by the PM), while
   visual UI, game-engine, asset, and 3D work stays with `ui-designer`; `dev`
   was already merged into `engineer` and was inactive.
4. **No active route casts a removed role.** Feature, MVP, architecture,
   party-mode, PM, and SAD role tables are updated to the eight-role surface.
5. **Evidence.** Full suite, docs index, SAD check, and a new role-surface test
   pass.

## Current inventory

- 11 role packages; 10 active plus `dev` (`status = "inactive"`, merged into
  `engineer`).
- `b-analyst`: 27 references in 17 active files, including feature-agile
  roundtable casting, party-mode casting, four skill references, and SAD 05.
- `ux-designer`: 23 references in 13 active files, including feature-agile and
  feature-architecture stage ownership, MVP stage 5, the `osp-ux` review gate,
  party-mode casting, and the PM worker chain.
- `dev`: active references in architecture/party-mode casting and SAD history;
  the raw count is inflated by `.opencode/node_modules` noise.
- Retired-role rule: SAD 05 currently says retired roles keep their directories
  and worklogs. The client explicitly chose to remove the `dev` history package
  in this work item; the spec records that exception.

## Target structure

| Role | Duty |
|---|---|
| `am` | delivery router |
| `pm` | worker lead; absorbs b-analyst framing and the ux-designer UX contract via skills |
| `engineer` | implementer; already absorbed `dev` |
| `reviewer` | independent review |
| `architect` | architecture decision lead and design specialist |
| `algo-designer` | algorithm decision lead and design specialist |
| `ui-designer` | UI design, game engine, assets, 3D |
| `builder` | role-package creation and evolution (kept) |

Removed: `roles/b-analyst/`, `roles/ux-designer/`, `roles/dev/`.

## Batch plan

| Batch | Kind | Change | Baseline check | Rollback |
|---|---|---|---|---|
| B0 | baseline | Write this Spec; record role counts and references | full suite green | revert the Spec |
| B1 | migrate | Update skills, routes, docs, and tests that cast or describe the removed roles | full suite green; no removed role in active routes | revert the batch |
| B2 | contract | Delete the three role packages; update the SAD role tables and counts | exactly 8 `role.toml` files | restore from Git |
| B3 | verify | Add the role-surface test; run the suite, docs index, and SAD check | all green | revert to B1 |
| B4 | write-back | Kanban row, README/SAD notes, commit | docs index/SAD | revert the docs commit |

## Deletion list (client-confirmed)

```text
roles/b-analyst/
roles/ux-designer/
roles/dev/
```

Their contents are removed with the packages; `dev`'s worklog goes with it, per
the client decision recorded above.

## Acceptance criteria

- [x] Exactly 8 role packages, each with `role.toml` and `SKILL.md`: `am`,
      `pm`, `engineer`, `reviewer`, `architect`, `algo-designer`,
      `ui-designer`, `builder`.
- [x] `b-analyst`, `ux-designer`, and `dev` are absent from `roles/` and from
      active routes, skills, docs, and tests (historical ADRs and archives may
      keep the old names).
- [x] The PM worker chain and feature/MVP/architecture routes cast only the
      eight remaining roles.
- [x] Party-mode casting and the SAD role tables use only the eight roles.
- [x] The new role-surface test passes; full suite, docs index, and SAD check
      are green.
- [x] No delivery-chain duty, gate, or decision route is weakened or removed.

## Verification result (2026-12-11)

- `roles/` now has 8 packages: `algo-designer`, `am`, `architect`,
  `builder`, `engineer`, `pm`, `reviewer`, `ui-designer`.
- Removed 9 files across `roles/b-analyst/`, `roles/ux-designer/`, and
  `roles/dev/`.
- Active feature/MVP/architecture routes, party-mode casting, the PM worker
  chain, SAD 03/05/11, the data-and-state view, and the PRD role list now name
  only the eight roles.
- `tests/test_osp_role_surface.py` (5 tests) pins the surface; the routing test
  count is updated to 8.
- Full suite: `436 passed, 2 skipped`; docs index `OK (209 entries)`; SAD
  `OK (15 files, 0.4.2)`.

## Review and write-back

Reviewer verdict and worklog in the K106 worklog. Update SAD 03/05/06/11, the
README role list, the docs index, and the board. No new ADR is required; the
decision is recorded here and in the board row.

## Out of scope

- `builder` removal or folding role scaffolding into `osp-init`.
- Any new role, role rename, gate change, or skill change.
