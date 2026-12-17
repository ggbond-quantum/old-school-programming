---
id: adr-2026-12-17-remove-ui-designer-role
type: adr
work_item: null
status: accepted
supersedes: null
owner: client
created: 2026-12-17
---

# ADR: Remove the ui-designer role; assign UI design details to the PM and UI work to the engineer

- Date: 2026-12-17
- Status: accepted (client decision 2026-12-17)

## Context

The K106 role surface includes a `ui-designer` package for UI design,
game-engine operation, game-asset management, and 3D modeling. The Super-Agent
worker layer keeps the PM as the only client interface and only task
dispatcher; the worker order is `PM -> Architecture/Algorithm Designer ->
Engineer -> Reviewer -> PM`. UI design still lacks a confirmed path through
problem definition and grilling, and the `ui-designer` role creates a second
design owner who is not part of the PM's problem-definition loop.

## Decision

1. **Remove the role:** delete `roles/ui-designer/`; the active role packages
   are seven (`am`, `pm`, `architect`, `algo-designer`, `builder`, `engineer`,
   `reviewer`). `ui-designer` joins the removed-role list.
2. **PM owns every UI design detail:** on a UI-bearing Feature (user
   interface, game-engine operation, game-asset management, or 3D modeling),
   the PM runs the UI design frontier inside `osp-problem-definition`:
   brainstorm (`references/ui-design.md`), grill with at most four questions
   per round and the same tier caps, and repeat naming the UI path and one
   visible failure state. Confirmed details land in the Feature Spec
   `## UI design` (optional template section); no separate document type.
3. **Engineer implements:** the engineer implements the confirmed UI from the
   Spec and takes over game-engine operation, game-asset management, and 3D
   modeling; the `roles/engineer/SOUL.md` package records these duties.
4. **No new surface:** no new role, skill, route, stage, or document type;
   the registered skill surface stays at 38; the worker order string and the
   designer waiver in `.osp/plan.md` stand unchanged.
5. **History is not rewritten:** pre-2026-12-17 ADRs, specs, and worklogs keep
   their wording; this ADR records the change.

## Plain-language summary (mandatory, ≤ 150 words)

The team had a separate UI designer role, but UI design is part of defining
the problem. We remove that role. When a Feature touches a user interface,
game-engine operation, game assets, or 3D modeling, the PM asks the client
about every design detail through the normal problem-definition brainstorming,
grilling, and repeat-back, then writes the confirmed details into the Spec's
UI design section. The engineer builds the UI and handles the engine, asset,
and 3D work from that Spec. The PM stays the only client channel and the only
dispatcher, the worker order is unchanged, and no new skill, route, stage, or
document type is added. Old records keep their original wording.

## Alternatives considered

- Keep `ui-designer` and add a new `osp-ui-design` skill — rejected by client
  decision: it keeps a second design owner outside problem definition and adds
  a skill to the registered surface.
- Keep `ui-designer` for game-engine, asset, and 3D work only — rejected by
  client decision: those duties are implementation work and move to the
  engineer.

## Consequences

- Positive: one design owner for UI details, every UI detail confirmed with
  the client before the Spec, a simpler role surface, and no extra skill or
  route.
- Negative / costs: the PM carries more grill rounds on UI-bearing items;
  existing SAD/PRD references and role-surface tests update in the same item.
- Follow-ups: update the SAD views, PRD persona roster, skill contracts, Spec
  template, and role-surface tests; rebuild the docs index.
