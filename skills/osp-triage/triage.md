# OSP Triage — Size Rubrics and Lanes

Run `/osp-triage` first for the type, family, decision class, attention budget,
links, and capabilities. This file adds the per-type **size rubrics** and the
**lane choice**; it does not duplicate the generic triage.

## MVP entry checklist

`mvp` is always T-large; there is no MVP five-signal rubric. Before creating
the work item, confirm all three checks:

- `.osp/` exists; otherwise run `/osp-init` first.
- The repository has no runnable product code; a `prototype/<K>-<slug>` branch
  does not count as product code.
- No accepted product SAD exists under `docs/sad/`.

A failing check refuses `mvp` and names the correct route: existing code is a
Feature, an existing SAD is a Feature or Bug, and a decision with no product is
Architecture. An MVP never re-grades below T-large.

## Feature rubric

### Five signals (take the highest)

| Signal | T-small | T-medium | T-large |
|---|---|---|---|
| One-way door | None | Reversible interface change | Data migration, public API/protocol, dependency/runtime, release contract, security |
| Module impact | <=1 module, no interface change | 2–3 modules or a new internal component | Crosses module boundaries, changes an invariant, new module/subsystem |
| Footprint | <=2 files | 3–10 files | >10 files or a new subsystem |
| Product surface | Small user-visible behavior | A normal feature | Product scope, roadmap, multi-role flow |
| Uncertainty | None | Needs a spike | The spike may overturn the architecture |

- Any single T-large signal makes the item T-large.
- Otherwise, any T-medium signal makes it T-medium.
- Otherwise it is T-small.
- When in doubt, grade up. A wrong T-small is more expensive than an extra doc.

### Lane

| Size | Lane |
|---|---|
| T-small | `../osp-feature/routes/feature-agile.md` (compressed) |
| T-medium | `../osp-feature/routes/feature-agile.md` |
| T-large | `../osp-feature/routes/feature-architecture.md` |

### Re-grade boundaries

Re-grade only at:

1. intake;
2. after product definition;
3. after architecture design;
4. at child decomposition.

Any role may raise a size signal; the worker lead re-grades with this rubric and records
`size_history` in the primary document front-matter and the worklog.

### Upgrade and downgrade

- Upgrade preserves committed artifacts and switches at the next stage boundary.
  T-small -> T-medium adds the missing PRD/TRD work; T-medium -> T-large stops
  before implementation and enters the architecture lane on the same work item.
- Downgrade is allowed only before architecture design starts.
- A child Feature cannot be T-large; re-decompose the parent.

### Record

Append one line to the worklog and the primary document front-matter:

```
size_history: T-small -> T-medium @ product-definition (reason)
```

## Bug rubric

### Five signals (take the highest)

| Signal | T-small | T-medium | T-large |
|---|---|---|---|
| Deviation source | Implementation drift on one path | Contradicts PRD/TRD/contract in 1–3 modules, or a client-confirmed undocumented expectation | The design or invariant itself is wrong, or the expectation conflicts across boundaries |
| Root-cause locality | One function/module | 2–3 modules | Crosses a module boundary or an invariant |
| Blast radius | Isolated path | Shared path | Core data pipeline, persisted data, public contract |
| Fix reversibility | Code only | Interface or config change | Migration, public API/protocol, dependency/runtime |
| Reproducibility | Deterministic at unit level | Integration/environment level | Non-deterministic; needs an N-run signature |

- Any single T-large signal makes the item T-large.
- Otherwise, any T-medium signal makes it T-medium.
- Otherwise it is T-small.
- When in doubt, grade up. A wrong T-small is more expensive than an extra doc.

### Classification (before sizing)

- **Documented expectation** — the expected behavior is in the PRD, TRD, Spec,
  or a contract: it is a Bug.
- **Undocumented but client-confirmed expectation** — it is still a Bug; the
  writeback adds the missing PRD/TRD clarification (an ADR when the behavior is
  public and one-way).
- **New capability or scope** — it is not a Bug; create a Feature child
  (`parent=K<bug>`, `blocked_by` the scope-change framing decision). The Bug
  type never changes in place.
- **No recorded failure signature** — it is not a Bug; return to problem
  definition or triage it as a Feature.

### Lane

| Size | Lane |
|---|---|
| T-small | `../osp-bug/routes/bug-agile.md` (compressed) |
| T-medium | `../osp-bug/routes/bug-agile.md` |
| T-large | `../osp-bug/routes/bug-architecture.md` |

### Re-grade boundaries

Re-grade only at:

1. intake;
2. after framing;
3. after the RED root cause (and after impact analysis for T-large);
4. at child decomposition.

A root cause that points at an invariant or a module boundary triggers the
re-grade at the root-cause boundary. Any role may raise a size signal; the
worker lead re-grades with this rubric and records `size_history` in the
primary document front-matter and the worklog.

### Upgrade and downgrade

- Upgrade preserves committed artifacts and switches at the next stage boundary.
  T-small -> T-medium adds the framing/Spec work; T-medium -> T-large stops
  before the fix and enters the architecture lane on the same work item.
- Downgrade is allowed only before architecture design starts.
- A child Bug cannot be T-large; re-decompose the parent.

### Record

Append one line to the worklog and the primary document front-matter:

```
size_history: T-small -> T-medium @ framing (reason)
```

## Refactor rubric

### Five signals (take the highest)

| Signal | T-small | T-medium | T-large |
|---|---|---|---|
| Behavior risk | Isolated internal unit | Shared internal path | Public-contract-adjacent or core pipeline |
| Blast radius | <=1 module | 2-3 modules | Crosses module boundaries or the core pipeline |
| Seam/interface change | None | An internal seam with a few callers | A widely used internal seam or a contract-adjacent interface |
| Reversibility | Direct revert | Batch revert | One-way structural deletion or a removed seam |
| Test/characterization gap | Strong suite | Partial coverage or a few gaps | No reliable behavior signal; characterization needed |

- Any single T-large signal makes the item T-large.
- Otherwise, any T-medium signal makes it T-medium.
- Otherwise it is T-small.
- When in doubt, grade up. The acceptance contract is behavior preservation, so
  a missing signal is more expensive than extra evidence.

### Lane

| Size | Lane |
|---|---|
| T-small | `../osp-refactor/routes/refactor-agile.md` (compressed) |
| T-medium | `../osp-refactor/routes/refactor-agile.md` |
| T-large | `../osp-refactor/routes/refactor-architecture.md` |

### Re-grade boundaries

Re-grade only at:

1. intake;
2. after the inventory/scan;
3. after target design;
4. after the first batch.

A batch that reveals a behavior change or a public contract change re-grades the
item out of `refactor` (Feature or Architecture) rather than growing the
refactor.

### Upgrade and downgrade

- Upgrade preserves committed artifacts and switches at the next stage
  boundary. T-small -> T-medium adds the targeted scan and target checkpoint;
  T-medium -> T-large adds the full scan, behavior baseline, target design, doc
  review, and integrated acceptance.
- Downgrade is allowed only before target design starts.
- A refactor never splits into child Ks; a T-large refactor uses one Spec and
  expand-contract tickets.

### Record

Append one line to the worklog and the primary document front-matter:

```
size_history: T-small -> T-medium @ target-design (reason)
```

## Experiment rubric

### Five signals (take the highest)

| Signal | T-small | T-medium | T-large |
|---|---|---|---|
| Verdict impact | Local/reversible; no product decision | Changes a reversible design choice | Influences a one-way door, architecture, or public contract |
| Instrument complexity | One script or fixture | Multi-stage pipeline or a new harness | New data collection, external system, or multi-component |
| Run cost/duration | Minutes on one machine | Hours with repeated runs | Days, GPU, multi-node, or an expensive external service |
| Data sensitivity/volume | Synthetic, public, or small | Internal or moderate | Sensitive, large, or regulated |
| Reproducibility | Deterministic | Stochastic with a manageable N | Environment-dependent and hard to reproduce |

- Any single T-large signal makes the item T-large.
- Otherwise, any T-medium signal makes it T-medium.
- Otherwise it is T-small.
- When in doubt, grade up.

### Lane

| Question | Lane |
|---|---|
| Why does this happen / can we reproduce it? | `../osp-experiment/routes/experiment-diagnostic.md` |
| Is the hypothesis true / which candidate is better / is the algorithm valid? | `../osp-experiment/routes/experiment-validation.md` |

- A Bug diagnostic child cannot be T-large; a T-large diagnosis re-grades the
  parent Bug to T-large and enters its architecture lane.
- Algorithm, Feature, and standalone experiments may be T-large.
- A T-large validation adds a reviewer protocol design review before the run
  (agent-side, not a human touch).

### Re-grade boundaries

Re-grade only at:

1. intake;
2. after protocol;
3. after instrument GREEN;
4. at child decomposition.

Any role may raise a size signal; the worker lead re-grades with this rubric and records
`size_history` in the primary document front-matter and the worklog.

### Upgrade and downgrade

- Upgrade preserves committed artifacts and switches at the next stage boundary.
  T-small -> T-medium adds the full pre-registration; T-medium -> T-large adds
  the reviewer protocol design review and the full analysis plan.
- Downgrade is allowed only before the protocol is frozen.
- A child Experiment cannot exceed its parent's cap (a Bug diagnostic child is
  T-medium at most).

### Record

Append one line to the worklog and the primary document front-matter:

```
size_history: T-small -> T-medium @ protocol (reason)
```
