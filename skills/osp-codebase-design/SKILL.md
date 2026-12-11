---
name: osp-codebase-design
description: '[Design & refactoring] Design deep modules and the domain model, and prototype a design question: a small interface with a large implementation at a clean seam, the glossary and bounded contexts, or a throwaway logic/state walkthrough or UI variations. Use when designing a module interface, finding a deepening opportunity, deciding where a seam goes, modeling the domain, or prototyping a question that cannot be settled on paper. Not for the architecture spine, NFR sweep, or final ADR decisions.'
---

# OSP Codebase Design

## Overview

Design deep modules: a lot of behaviour behind a small interface, placed at a
clean seam, testable through that interface. The aim is leverage for callers,
locality for maintainers, and testability for everyone. This skill produces the
module/seam part of the TRD; `osp-architecture-design` owns the final spine.

## Glossary

Use these terms exactly.

- **Module**: anything with an interface and an implementation, scale-agnostic
  (a function, class, package, or tier-spanning slice). Avoid "unit",
  "component", "service".
- **Interface**: everything a caller must know to use the module correctly:
  signature, invariants, ordering, error modes, configuration, performance.
- **Implementation**: what is inside the module. Distinct from **adapter**.
- **Adapter**: a concrete thing that satisfies an interface at a seam; a role,
  not a substance.
- **Depth**: leverage at the interface. A module is deep when a large amount of
  behaviour sits behind a small interface; shallow when the interface is nearly
  as complex as the implementation.
- **Seam**: a place where behaviour can be altered without editing in that
  place; where an interface lives.
- **Leverage**: what callers get from depth. **Locality**: what maintainers get.

## Deep vs shallow

A deep module has a small interface and a large implementation. A shallow
module has a large interface and a thin implementation. When designing an
interface, ask:

- Can I reduce the number of methods?
- Can I simplify the parameters?
- Can I hide more complexity inside?

## Principles

- **Depth is a property of the interface, not the implementation.** A deep
  module may be internally composed of small, mockable parts.
- **The deletion test.** Delete the module in your mind. If complexity vanishes,
  it was a pass-through. If it reappears across N callers, it earns its keep.
- **The interface is the test surface.** Callers and tests cross the same seam.
- **One adapter means a hypothetical seam; two adapters make it real.** Do not
  introduce a seam until something actually varies across it.
- **Internal seams belong to the implementation**, used by its own tests; they
  are not part of the public interface.

## Blank-slate mode (MVP)

When the board row's type is `mvp`, there is no existing code. Read the living
PRD, the confirmed MVP scope, the greenfield recon, and the SAD/change-TRD
drafts instead of real code. Design the initial module map, interfaces, seams,
and allowed dependency directions; run the deletion test on every proposed
module; mark a seam with no real variation across it as hypothetical. The
output is a SAD 05/08 proposal plus a TRD module chapter. Do not analyse or
invent existing code; the recon already recorded that no product code exists.

## Designing for testability

1. Accept dependencies; do not create them inside the module.
2. Return results; do not produce hidden side effects.
3. Keep the surface area small: fewer methods and parameters mean simpler setup.

## OSP output

- `docs/sad/05_building_block_view.md` — a **Module & seam map** section:
  modules, interfaces, seams, adapters, allowed dependencies.
- `docs/sad/08_crosscutting_concepts.md` — module, code, and test-surface rules.
- `docs/trd/<date>-<change>.md` — change-level technical requirements when the
  change needs one.
- `docs/adr/<date>-<slug>.md` — only for a non-obvious seam decision.

Write a **SAD view delta**, not a competing architecture document. The architect
merges it in `osp-architecture-design`; one writer per SAD file.

## Procedure

1. Read the confirmed problem definition, the full-repo scan, the active Specs,
   and the real code; in blank-slate mode, read the greenfield recon, the PRD,
   and the MVP scope instead of real code.
2. Map the current or proposed modules, interfaces, seams, and adapters.
3. Run the deletion test on each candidate module and seam.
4. Propose the smallest interface that carries the behaviour.
5. Show the map and the trade-offs to the client when a seam choice is
   load-bearing; otherwise record it in the TRD.
6. Write the SAD view delta (or a change-TRD delta when needed) and, when needed, the seam ADR.
7. Return the delta and the open questions to `osp-architecture-design`.

## Boundaries

- No architecture paradigm, invariants, NFR sweep, or component-boundary map;
  those belong to `osp-architecture-design`.
- No production code changes; this skill designs, it does not refactor.
- Do not introduce a seam without a real variation across it.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.

## Done and evidence

- The module/seam map and conventions delta exist at the TRD paths.
- Every proposed seam has a stated variation or is marked hypothetical.
- Every non-obvious seam decision has an ADR.
- The client has seen the load-bearing choices; the rest is recorded.
- In blank-slate mode, every module and seam traces to a PRD requirement or an
  MVP scope item, and the map does not claim existing-code facts.
- Evidence: the map, the delta path, the ADR list, and the open questions.

## Merged references (K103)

| Mode | Reference | Absorbed from |
|---|---|---|
| domain-modeling | `references/osp-domain-modeling.md` | `osp-domain-modeling` |
| prototype | `references/osp-prototype.md` | `osp-prototype` |
