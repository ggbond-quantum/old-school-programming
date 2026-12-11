---
id: spec-2026-12-07-ui-designer-role
type: spec
work_item: K82
status: accepted
supersedes: null
owner: am
created: 2026-12-07
---

# Spec: Add the ui-designer role

- Date: 2026-12-07
- Status: accepted
- Traces to: [SAD 05 building block view](../sad/05_building_block_view.md) (role
  package contract); [SAD 03 context](../sad/03_context_and_scope.md)
- Tech refs: `roles/ux-designer/` (package template); `tests/test_osp_routing.py`;
  `skills/osp-workflow/SKILL.md`

## Background

The roster has no owner for user-interface design, game-engine operation, game
asset management, or 3D modeling. The client wants a `ui-designer` role that
the AM can wake during implementation whenever a request touches UI, 3D
modeling, or game assets.

## Goals and non-goals

**Goals**

- One new active role package `roles/ui-designer/` following the K64 package
  contract (SOUL.md persona + role.toml machine config + SKILL.md procedure).
- An AM invocation rule for the implementation stage.
- Roster surfaces synced.

**Non-goals**

- No new skills; menu entries point at existing `osp-ux` and `osp-prototype`.
- No roles.db changes (legacy table deleted in K81).
- No engine/3D tooling built into OSP — Blender/Godot/UE stay native
  capabilities routed via preflight + `.osp/capabilities.md`.

## Decisions

| # | Decision |
|---|---|
| D1 | Persona: **Victor — UI Designer**. Identity: pixel discipline meets engine pragmatism. Style: visual-first, picture before parameters, asset-budget aware. Principles: playability over spectacle; every asset carries a budget (poly/texture/memory); every UI state is revertible. |
| D2 | Menu: `CU` (skill `osp-ux`, participate in UI design) and `PT` (skill `osp-prototype`, throwaway UI variations). No prompt-type entries for engine/3D/asset work — those are native capabilities. |
| D3 | Invocation rule lands in `skills/osp-workflow/protocol.md` stage 5 (moved from the retired `skills/osp-workflow/SKILL.md` on 2026-12-11): during implementation the AM may wake `ui-designer` when the request touches UI, 3D modeling, or game assets. |
| D4 | Roster sync: routing test role count 11→12 (with K82 comment); SAD 05 (Counsel list + on-demand row), SAD 03 specialists list, and `.osp/context/architecture.md` (roles 11→12 + directory entry) updated. |

## Acceptance criteria

- [x] AC1 `roles/ui-designer/` holds SOUL.md + role.toml + SKILL.md; role.toml parses (tomllib), menu codes unique, id matches the directory; SKILL.md carries the four duties (UI design, game-engine operation, game-asset management, 3D modeling) and the standard preflight. (TOML OK, menu [CU, PT])
- [x] AC2 `tests/test_osp_routing.py` asserts 12 roles and the preflight/routing-gap test passes for ui-designer. (8 passed)
- [x] AC3 `skills/osp-workflow/protocol.md` stage 5 carries the ui-designer invocation rule (moved from `SKILL.md` on 2026-12-11).
- [x] AC4 Roster surfaces updated: SAD 05 (Counsel node + on-demand row), SAD 03 (specialists list), `.osp/context/architecture.md` (roles 12 + directory entry).
- [x] AC5 Full pytest suite passes; SAD check OK. (323 passed, 2 skipped in 68.36s; sad OK 15 files 0.3.2; one earlier full-suite run showed 2 flaky failures under concurrent-session interference, stable on rerun)
