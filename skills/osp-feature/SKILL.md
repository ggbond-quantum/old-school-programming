---
name: osp-feature
description: '[Requirements & product] Run a Feature work item: add, build, change, or improve product behavior. Not for bugs, experiments, architecture, or algorithms.'
---

# OSP Feature

The delivery workflow for new or changed product behavior and one of the
four type workflows.

## Trigger

- Run a Feature work item: add, build, change, or improve product behavior.
- Not for bugs, experiments, architecture, or algorithms.

## Procedure

1. Run `/osp-triage` to record type `feature`, family, size, decision class,
   attention budget, links, and capabilities, and to create `K<n>`. Grade the
   size with the rubric in `../osp-triage/triage.md`, then pick the lane:
   - T-small — `routes/feature-agile.md`: framing → implement → evidence
     review → merge+accept.
   - T-medium — `routes/feature-agile.md`: framing → design deltas → one
     convergence pass → implement → review → merge+accept.
   - T-large — `routes/feature-refactor.md`: framing → behavior baseline →
     scan → target design → decision → structural batches → behavior tickets →
     propagation → integrated acceptance.
2. T-large uses the refactor method without switching type; the
   one-parent/no-child-K contract, behavior-last batching, and lane deltas
   live in `routes/feature-refactor.md`.
3. Artifacts follow the route stage tables and the Feature document tiers in
   `../osp-workflow/doc-system.md`.
4. Slice the work with `osp-tickets` (`../osp-tickets/SKILL.md`) as the routes
   direct; ticket RED/GREEN and acceptance come from the Spec.
5. A Feature spike creates a validation Experiment child (`osp-experiment`,
   `--parent K<feature>`, `blocked_by` the spike decision); the result returns
   to the Feature's decision, and a scope change follows the Feature's size
   path.

## Recipes

| Recipe | Read when |
|---|---|
| `routes/feature-agile.md` | T-small or T-medium lane |
| `routes/feature-refactor.md` | T-large lane |
| `../osp-refactor/SKILL.md` | T-large refactor method |
| `../osp-integrated-acceptance/references/baseline.md` | `osp-integrated-acceptance` baseline mode: record and verify the behavior baseline |
| `../osp-problem-definition/SKILL.md` | Framing method |
| `../osp-codebase-design/SKILL.md` | Design method (deep modules, domain model) |
| `../osp-architecture-design/SKILL.md` | Design method (architecture spine, ADR) |

T-large lane skills: `osp-refactor`, `osp-doc-review`, `osp-propagate`, and
`osp-integrated-acceptance` (baseline mode).

## Gates

- Framing gate: `osp-problem-definition` runs before any durable document
  (`../osp-problem-definition/SKILL.md`).
- T-large baseline, target, and behavior gates: `routes/feature-refactor.md`
  (Route checklist) and `../osp-refactor/references/tlarge-lane.md`.
- Review, commit, merge+accept, and done gates: the Feature review matrix in
  `../osp-workflow/review.md` and the shared gates in
  `../osp-workflow/protocol.md`.

## Stop

- No product decision without the client's framing and acceptance gate.
- No standalone architecture decision; architecture design is a stage inside
  the item and uses `osp-architecture-design`.
- No bug repro workflow; use `osp-bug` when existing behavior is wrong.
- No execution; the route dispatches to the specialist roles.
- Never self-accept.
