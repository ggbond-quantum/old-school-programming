---
name: osp-codebase-design
description: '[Design & refactoring] Design deep modules, domain models, and throwaway prototypes at clean seams. Not for the architecture spine or ADRs.'
---

# OSP Codebase Design

## Trigger

- A design needs its module/seam map, domain model, or a throwaway prototype
  before decisions harden.
- Not for the architecture spine or ADRs.

## Procedure

Produces the module/seam part of the TRD; `../osp-architecture-design/SKILL.md`
owns the final spine.

### Terms (use exactly)

- **Module**: anything with an interface and an implementation, scale-agnostic;
  avoid "unit", "component", "service".
- **Interface**: everything a caller must know — signature, invariants,
  ordering, error modes, configuration, performance.
- **Implementation**: what is inside; distinct from **adapter**, a concrete
  thing satisfying an interface at a seam (a role, not a substance).
- **Depth**: much behaviour behind a small interface; shallow = the interface
  is nearly as complex as the implementation.
- **Seam**: where behaviour can be altered without editing in that place.
- **Leverage**: what callers get from depth. **Locality**: what maintainers get.

### Principles

- Depth is a property of the interface, not the implementation.
- Deletion test: delete the module in your mind; complexity that vanishes was
  pass-through, complexity that reappears across N callers earns its keep.
- The interface is the test surface; callers and tests cross the same seam.
- One adapter means a hypothetical seam; two make it real.
- Internal seams belong to the implementation and its own tests.
- Design for testability: accept dependencies, return results, keep the
  surface small.

### Blank-slate mode (MVP)

Board row type `mvp`: no existing code. Read the living PRD, confirmed MVP
scope, greenfield recon, and SAD/change-TRD drafts instead. Design the initial
module map, interfaces, seams, and dependency directions; deletion-test every
module; mark seams with no real variation hypothetical. Output: a SAD 05/08
proposal plus a TRD module chapter. Do not analyse or invent existing code.

### Steps

1. Read the confirmed problem definition, full-repo scan, active Specs, and
   real code (blank-slate inputs above instead).
2. Map modules, interfaces, seams, adapters; deletion-test each candidate.
3. Propose the smallest interface that carries the behaviour.
4. Show load-bearing seam choices to the client; record the rest in the TRD.
5. Write the SAD view delta, the change-TRD delta when needed, and the seam
   ADR for a non-obvious seam decision; return them with the open questions
   to `osp-architecture-design`.

Outputs: `docs/sad/05_building_block_view.md` (Module & seam map),
`docs/sad/08_crosscutting_concepts.md` (module, code, test-surface rules),
`docs/trd/<date>-<change>.md`, `docs/adr/<date>-<slug>.md`. Write a SAD view
delta, not a competing architecture document; one writer per SAD file.

## Recipes

| Recipe | Read when |
|---|---|
| `references/domain-modeling.md` | Modeling terms, invariants, bounded contexts |
| `references/prototype.md` | Answering a design question with a throwaway prototype |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Evidence: module/seam map, delta path, ADR list, open questions; every seam
  states its variation or is marked hypothetical; every non-obvious seam
  decision has an ADR; the client saw the load-bearing choices.
- Blank-slate: every module and seam traces to a PRD requirement or MVP scope
  item; no existing-code claims.

## Stop

- No architecture paradigm, invariants, NFR sweep, or component-boundary map;
  those belong to `osp-architecture-design`.
- No production code changes; this skill designs, it does not refactor.
- No seam without a real variation across it.
- Never self-accept.