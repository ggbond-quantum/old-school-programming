# OSP Triage — Size Rubrics and Lanes

Run `/osp-triage` first for type, family, decision class, attention budget,
links, and capabilities. This file owns the size rubrics and lane choice.

## Common rules

- Highest signal wins: any T-large signal makes the item T-large; else any
  T-medium makes it T-medium; else T-small. In doubt, grade up.
- Any role may raise a signal; the worker lead re-grades here and records
  `size_history` in the primary document front-matter and worklog:
  `size_history: T-small -> T-medium @ <boundary> (reason)`.
- Upgrade keeps committed artifacts, switching at the next stage boundary;
  downgrade only before the type's freeze point. A child cannot exceed its cap.

## MVP entry checklist

`mvp` is always T-large; no five-signal rubric. Confirm all three: `.osp/`
exists (else run `/osp-init`); the repository has no runnable product code (a
`prototype/<K>-<slug>` branch does not count); no accepted product SAD exists
under `docs/sad/`. A failing check refuses `mvp`
and names the correct route: existing code is a Feature; an existing SAD is a
Feature or Bug. An MVP never re-grades below T-large.

## Feature rubric

| Signal | T-small | T-medium | T-large |
|---|---|---|---|
| One-way door | None | Reversible interface change | Data migration, public API/protocol, dependency/runtime, release contract, security |
| Module impact | <=1 module, no interface change | 2–3 modules or a new internal component | Crosses module boundaries, changes an invariant, new module/subsystem |
| Footprint | <=2 files | 3–10 files | >10 files or a new subsystem |
| Product surface | Small user-visible behavior | A normal feature | Product scope, roadmap, multi-role flow |
| Uncertainty | None | Needs a spike | The spike may overturn the architecture |

| Size | Lane |
|---|---|
| T-small | `../osp-feature/routes/feature-agile.md` (compressed) |
| T-medium | `../osp-feature/routes/feature-agile.md` |
| T-large | `../osp-feature/routes/feature-refactor.md` |

Re-grade at intake, after product definition, after architecture design, and at
child decomposition. T-small -> T-medium adds the missing PRD/TRD work;
T-medium -> T-large stops before implementation and enters the refactor lane.
Downgrade only before architecture design; a child Feature cannot be T-large.

## Bug rubric

| Signal | T-small | T-medium | T-large |
|---|---|---|---|
| Deviation source | Implementation drift on one path | Contradicts PRD/TRD/contract in 1–3 modules, or a client-confirmed undocumented expectation | The design or invariant itself is wrong, or the expectation conflicts across boundaries |
| Root-cause locality | One function/module | 2–3 modules | Crosses a module boundary or an invariant |
| Blast radius | Isolated path | Shared path | Core data pipeline, persisted data, public contract |
| Fix reversibility | Code only | Interface or config change | Migration, public API/protocol, dependency/runtime |
| Reproducibility | Deterministic at unit level | Integration/environment level | Non-deterministic; needs an N-run signature |

Classification (before sizing):

- Documented expectation (PRD/TRD/Spec/contract) — a Bug.
- Undocumented but client-confirmed expectation — a Bug; writeback adds the
  missing PRD/TRD clarification (an ADR when public and one-way).
- New capability or scope — a Feature child (`parent=K<bug>`, `blocked_by`
  the scope-change framing decision); the Bug type never changes in place.
- No recorded failure signature — not a Bug; return to problem definition or
  triage it as a Feature.

| Size | Lane |
|---|---|
| T-small | `../osp-bug/routes/bug-agile.md` (compressed) |
| T-medium | `../osp-bug/routes/bug-agile.md` |
| T-large | `../osp-bug/routes/bug-refactor.md` |

Re-grade at intake, after framing, after the RED root cause (impact analysis
for T-large), and at child decomposition; an invariant or module-boundary root
cause re-grades at that boundary. T-small -> T-medium adds framing/Spec work;
T-medium -> T-large stops before the fix. Downgrade only before architecture
design; a child Bug cannot be T-large.

## Experiment rubric

| Signal | T-small | T-medium | T-large |
|---|---|---|---|
| Verdict impact | Local/reversible; no product decision | Changes a reversible design choice | Influences a one-way door, architecture, or public contract |
| Instrument complexity | One script or fixture | Multi-stage pipeline or a new harness | New data collection, external system, or multi-component |
| Run cost/duration | Minutes on one machine | Hours with repeated runs | Days, GPU, multi-node, or an expensive external service |
| Data sensitivity/volume | Synthetic, public, or small | Internal or moderate | Sensitive, large, or regulated |
| Reproducibility | Deterministic | Stochastic with a manageable N | Environment-dependent and hard to reproduce |

| Question | Lane |
|---|---|
| Why does this happen / can we reproduce it? | `../osp-experiment/routes/experiment-diagnostic.md` |
| Is the hypothesis true / which candidate is better / is the algorithm valid? | `../osp-experiment/routes/experiment-validation.md` |

Re-grade at intake, after protocol, after instrument GREEN, and at child
decomposition. A Bug diagnostic child is T-medium at most; a T-large diagnosis
re-grades the parent Bug into its refactor lane. Feature and
standalone experiments may be T-large; a T-large validation adds an agent-side
protocol design review before the run (not a human touch). T-small -> T-medium
adds full pre-registration; T-medium -> T-large adds the design review and full
analysis plan. Downgrade only before the protocol freezes.