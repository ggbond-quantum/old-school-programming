---
name: osp-codebase-design
description: '[Design & refactoring] Design deep modules, domain models, and throwaway prototypes at clean seams. Not for the architecture spine or ADRs.'
---

# OSP Codebase Design

Shape the module, domain-model, and prototype parts of a design at clean seams.

## Trigger

- Design deep modules, domain models, and throwaway prototypes at clean seams.
- A design needs its module/seam map, domain model, or a throwaway prototype before decisions harden.
- Not for the architecture spine or ADRs.

## Procedure

This skill produces the module/seam part of the TRD; `../osp-architecture-design/SKILL.md` owns the final spine.

### Terms (use exactly)

- **Module**: anything with an interface and an implementation, scale-agnostic (a function, class, package, or tier-spanning slice); avoid "unit", "component", "service".
- **Interface**: everything a caller must know to use the module correctly — signature, invariants, ordering, error modes, configuration, performance.
- **Implementation**: what is inside the module; distinct from **adapter**.
- **Adapter**: a concrete thing that satisfies an interface at a seam; a role, not a substance.
- **Depth**: leverage at the interface; deep = much behaviour behind a small interface, shallow = the interface is nearly as complex as the implementation.
- **Seam**: a place where behaviour can be altered without editing in that place; where an interface lives.
- **Leverage**: what callers get from depth. **Locality**: what maintainers get.

### Principles

- **Depth is a property of the interface, not the implementation**; a deep module may be internally composed of small, mockable parts.
- **The deletion test**: delete the module in your mind; if complexity vanishes it was a pass-through, if it reappears across N callers it earns its keep.
- **The interface is the test surface**; callers and tests cross the same seam.
- **One adapter means a hypothetical seam; two adapters make it real**; do not introduce a seam until something actually varies across it.
- **Internal seams belong to the implementation**, used by its own tests; they are not part of the public interface.
- A deep module has a small interface and a large implementation; when designing an interface ask: can I reduce the number of methods, simplify the parameters, hide more complexity inside?
- Design for testability: accept dependencies (do not create them inside the module); return results (no hidden side effects); keep the surface small (fewer methods and parameters mean simpler setup).

### Blank-slate mode (MVP)

When the board row's type is `mvp`, there is no existing code. Read the living PRD, the confirmed MVP scope, the greenfield recon, and the SAD/change-TRD drafts instead of real code. Design the initial module map, interfaces, seams, and allowed dependency directions; run the deletion test on every proposed module; mark a seam with no real variation as hypothetical. The output is a SAD 05/08 proposal plus a TRD module chapter. Do not analyse or invent existing code.

### OSP output

- `docs/sad/05_building_block_view.md` — a **Module & seam map** section: modules, interfaces, seams, adapters, allowed dependencies.
- `docs/sad/08_crosscutting_concepts.md` — module, code, and test-surface rules.
- `docs/trd/<date>-<change>.md` — change-level technical requirements when the change needs one.
- `docs/adr/<date>-<slug>.md` — only for a non-obvious seam decision.
- Write a **SAD view delta**, not a competing architecture document; the architect merges it in `osp-architecture-design`; one writer per SAD file.

### Steps

1. Read the confirmed problem definition, the full-repo scan, the active Specs, and the real code; in blank-slate mode, read the greenfield recon, PRD, and MVP scope instead.
2. Map the current or proposed modules, interfaces, seams, and adapters.
3. Run the deletion test on each candidate module and seam.
4. Propose the smallest interface that carries the behaviour.
5. Show the map and trade-offs to the client when a seam choice is load-bearing; otherwise record it in the TRD.
6. Write the SAD view delta (or a change-TRD delta when needed) and, when needed, the seam ADR.
7. Return the delta and the open questions to `osp-architecture-design`.

### Done and evidence

The module/seam map and conventions delta exist at the TRD paths. Every proposed seam has a stated variation or is marked hypothetical; every non-obvious seam decision has an ADR. The client has seen the load-bearing choices; the rest is recorded. In blank-slate mode, every module and seam traces to a PRD requirement or an MVP scope item, and the map does not claim existing-code facts. Evidence: the map, the delta path, the ADR list, and the open questions.

## Recipes

| Recipe | Read when |
|---|---|
| `references/domain-modeling.md` | Modeling the domain, its terms, invariants, and bounded contexts |
| `references/prototype.md` | Answering a design question with a throwaway prototype |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Inputs before design: confirmed problem definition, full-repo scan, active Specs, real code; blank-slate mode uses greenfield recon, PRD, and MVP scope.
- Output lands as SAD 05/08 delta, TRD chapter, and seam ADR; one writer per SAD file.
- Evidence: module/seam map, delta path, ADR list, open questions; every seam states its variation or is marked hypothetical.

## Stop

- No architecture paradigm, invariants, NFR sweep, or component-boundary map; those belong to `osp-architecture-design`.
- No production code changes; this skill designs, it does not refactor.
- Do not introduce a seam without a real variation across it.
- Never self-accept.
