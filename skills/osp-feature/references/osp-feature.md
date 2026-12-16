# OSP Feature

Feature is the delivery workflow for new or changed product behavior. It is one
of the four type workflows; shared contracts live in
`../osp-workflow/protocol.md`, and `osp-triage` owns the type/size/router
record.

## Entry

Run `/osp-triage` to record type `feature`, family, size, decision class,
attention budget, links, and capabilities, and to create `K<n>`. Then use the
size rubric in `../osp-triage/triage.md` and choose the lane.

## Size route

| Size | Lane | Stage shape |
|---|---|---|
| T-small | `routes/feature-agile.md` | Framing -> implement -> evidence review -> merge+accept |
| T-medium | `routes/feature-agile.md` | Framing -> design deltas -> one convergence pass -> implement -> review -> merge+accept |
| T-large | `routes/feature-refactor.md` | Framing -> behavior baseline -> scan -> target design -> decision -> structural batches -> behavior tickets -> propagation -> integrated acceptance |

A T-large Feature uses the refactor method; it does not switch type. It is one
parent Spec, one parent branch, and one merge, with no child Ks. The structural
batches are behavior-preserving; the Feature's behavior change is the final
batch.

## Artifacts

| Artifact | Owner | When |
|---|---|---|
| Spec `docs/specs/<date>-<slug>.md` | PM (worker lead) | Every tier; the requirement artifact |
| PRD overview and phase document | PM | T-medium and T-large |
| change TRD, SAD deltas, ADR(s) | architect | When the design changes a technical route, an SAD view, or a one-way door |
| Behavior baseline | engineer + architect | T-large, before the first structural change |

## Gates

- Framing gate: `osp-problem-definition` runs before any durable document; the
  client confirms the problem and the requirement artifact is committed.
- Baseline gate: T-large records `## Behavior baseline` before the first
  structural change; a red baseline blocks the structural batches.
- Target gate: T-large designs the target before batches; a one-way target
  needs an ADR and the client decision.
- Behavior gate: the Feature behavior change lands as the final behavior
  tickets planned by `osp-tickets` (`../../osp-tickets/SKILL.md`), each with
  RED/GREEN and its Spec acceptance criteria; no structural batch hides a
  behavior change.
- Review, commit, merge+accept, and done gates: the Feature review matrix in
  `../osp-workflow/review.md` and the shared gates in
  `../osp-workflow/protocol.md`.

## Experiment spike

A Feature spike creates a validation Experiment child (`osp-experiment`,
`--parent K<feature>`, `blocked_by` the spike decision). The result returns to
the Feature's decision; a scope change follows the Feature's size path.

## Boundaries

- No product decision without the client's framing and acceptance gate.
- No standalone architecture decision; architecture design is a stage inside the
  item and uses `osp-architecture-design`.
- No bug repro workflow; use `osp-bug` when existing behavior is wrong.
- No execution; the route dispatches to the specialist roles.

## References

- Agile lane: `routes/feature-agile.md`
- Refactor lane: `routes/feature-refactor.md`
- Shared gates: `../osp-workflow/protocol.md`
- Size rubric: `../osp-triage/triage.md`
- Framing method: `../osp-problem-definition/SKILL.md`
- Design methods: `../osp-codebase-design/SKILL.md`,
  `../osp-architecture-design/SKILL.md`
- Refactor method: `../osp-refactor/SKILL.md`
- Lane skills: `osp-baseline`, `osp-doc-review`, `osp-propagate`,
  `osp-integrated-acceptance`
- Experiment: `../osp-experiment/SKILL.md`
