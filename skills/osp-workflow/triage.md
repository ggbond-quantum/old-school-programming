# OSP Feature Triage — Size and Lane

Run `/osp-triage` first for the type, family, decision class, attention budget,
links, and capabilities. This file adds the **Feature size rubric** and the
**lane choice**; it does not duplicate the generic triage.

## Five signals (take the highest)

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

## Lane

| Size | Lane |
|---|---|
| T-small | `routes/feature-agile.md` (compressed) |
| T-medium | `routes/feature-agile.md` |
| T-large | `routes/feature-architecture.md` |

## Re-grade boundaries

Re-grade only at:

1. intake;
2. after product definition;
3. after architecture design;
4. at child decomposition.

Any role may raise a size signal; the AM re-grades with this rubric and records
`size_history` in the primary document front-matter and the worklog.

## Upgrade and downgrade

- Upgrade preserves committed artifacts and switches at the next stage boundary.
  T-small -> T-medium adds the missing PRD/TRD work; T-medium -> T-large stops
  before implementation and enters the architecture lane on the same work item.
- Downgrade is allowed only before architecture design starts.
- A child Feature cannot be T-large; re-decompose the parent.

## Record

Append one line to the worklog and the primary document front-matter:

```
size_history: T-small -> T-medium @ product-definition (reason)
```
