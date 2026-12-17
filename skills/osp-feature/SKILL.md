---
name: osp-feature
description: '[Requirements & product] Run a Feature work item: add, build, change, or improve product behavior. Not for bugs, experiments, architecture, or algorithms.'
---

# OSP Feature

One of the four type workflows: the delivery route for new or changed
product behavior.

## Trigger

- Run a Feature work item: add, build, change, or improve product behavior.
- A UI-bearing Feature adds the PM's UI design frontier and engineer
  implementation (UI, game-engine operation, game-asset management, 3D
  modeling) inside the same route.
- Not for bugs, experiments, architecture, or algorithms.

## Procedure

1. Run `/osp-triage` (type `feature`; size per `../osp-triage/triage.md`) to
   create `K<n>`, then pick the lane:
   - T-small — `routes/feature-agile.md`: framing → implement → evidence
     review → merge+accept.
   - T-medium — `routes/feature-agile.md`: framing → design deltas → one
     convergence pass → implement → review → merge+accept.
   - T-large — `routes/feature-refactor.md`: the shared T-large refactor lane.
2. T-large keeps the Feature type; the one-item/no-child-K contract,
   behavior-last batching, and lane deltas live in `routes/feature-refactor.md`.
3. Artifacts follow the route stage tables and the Feature tiers in
   `../osp-workflow/doc-system.md`; slice with `osp-tickets` as the routes
   direct.
4. A Feature spike creates a validation Experiment child (`osp-experiment`,
   `--parent K<feature>`, `blocked_by` the spike decision); its result feeds
   the Feature's decision; a scope change follows the Feature's size path.
5. UI-bearing Feature: the PM owns every UI design detail through
   `osp-problem-definition` (brainstorm, grill, repeat) and records the
   confirmed details in the Spec `## UI design`; the engineer implements them,
   including game-engine operation, game-asset management, and 3D modeling.
   No extra role, stage, route, or skill.

## Recipes

| Recipe | Read when |
|---|---|
| `routes/feature-agile.md` | T-small or T-medium lane |
| `routes/feature-refactor.md` | T-large lane |
| `../osp-refactor/SKILL.md` | T-large refactor method |
| `../osp-integrated-acceptance/references/baseline.md` | Baseline mode: record and verify the behavior baseline |
| `../osp-problem-definition/SKILL.md` | Framing method |
| `../osp-problem-definition/references/ui-design.md` | UI-bearing Feature: UI design frontier and Spec section |
| `../osp-codebase-design/SKILL.md` | Design method (deep modules, domain model) |
| `../osp-architecture-design/SKILL.md` | Design method (architecture spine, ADR) |

T-large lane skills: `osp-refactor`, `osp-doc-review`, `osp-propagate`, and
`osp-integrated-acceptance` (baseline mode).

## Gates

- Framing gate: `osp-problem-definition` before any durable document.
- T-large gates: `routes/feature-refactor.md` (Route checklist) and
  `../osp-refactor/references/tlarge-lane.md`.
- Review, commit, merge+accept, done: the Feature review matrix in
  `../osp-workflow/review.md`; shared gates in `../osp-workflow/protocol.md`.

## Stop

- No product decision without the client's framing and acceptance gate.
- No standalone architecture decision; use `osp-architecture-design` as a
  stage inside the item.
- No bug repro workflow; use `osp-bug` when existing behavior is wrong.
- No execution; the route dispatches to the specialist roles.
- Never self-accept.