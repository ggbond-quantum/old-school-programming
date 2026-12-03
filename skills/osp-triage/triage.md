# OSP Triage — Size Rubrics and Lanes

Run `/osp-triage` first for the type, family, decision class, attention budget,
links, and capabilities. This file adds the per-type **size rubrics** and the
**lane choice**; it does not duplicate the generic triage.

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

Any role may raise a size signal; the AM re-grades with this rubric and records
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
re-grade at the root-cause boundary. Any role may raise a size signal; the AM
re-grades with this rubric and records `size_history` in the primary document
front-matter and the worklog.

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
