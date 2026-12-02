---
id: spec-2026-12-02-architecture-design-stage-design
type: spec
work_item: K47
status: satisfied
supersedes: null
owner: architect
created: 2026-12-02
---

# Spec: Architecture Design Stage — Codebase, Domain, Architecture, UX, Prototype

- Date: 2026-12-02
- Status: satisfied
- traces_to: TRD [02](../trd/2026-12-02-super-agent-workflow/02-lifecycle-and-gates.md) / [05](../trd/2026-12-02-super-agent-workflow/05-state-layout-and-file-contracts.md); ADR [Feature route structure](../adr/2026-12-02-feature-route-structure.md)
- Tech refs: `skills/osp-architecture/`, `skills/osp-ux/`, `skills/osp-workflow/routes/feature-*.md`

## Background

The Feature route now starts with problem definition and then a full-repository
scan. What remains is the architecture design and decision stage: turning the
confirmed problem into binding architecture decisions, a domain vocabulary, a
module/seam map, a UX contract, and — only when needed — a throwaway prototype.

The existing `osp-architecture` already carries the architecture spine (ADR +
TRD), but it mixes three distinct jobs: codebase design vocabulary, domain
modeling, and the architecture decision record. This design splits it, keeps
`osp-ux`, and adds `osp-prototype`.

## Decision summary

| # | Decision |
|---|---|
| 1 | Split `osp-architecture` into `osp-codebase-design`, `osp-domain-modeling`, and `osp-architecture-design`; keep `osp-ux`; add `osp-prototype`. Delete the old `osp-architecture` skill and migrate references. |
| 2 | Use the OSP document model: ADR + TRD `architecture.md` / `conventions.md`; UX in PRD `user-flows.md` / `features.md`; add `docs/CONTEXT.md`; do not add BMAD `DESIGN.md` / `EXPERIENCE.md`. |
| 3 | Stage order: full-repo scan → UX contract (if user-visible) → domain model → codebase design → architecture design → prototype (conditional) → review → client decision. |
| 4 | Conditional by tier: T-small none; T-medium codebase design + architecture spine + domain modeling when fuzzy; T-large full UX + domain + codebase + architecture + prototype when a question cannot be settled on paper. |
| 5 | Every method produces a TRD delta; the architect is the sole writer of the TRD and merges the deltas in `osp-architecture-design`; one writer per file. |
| 6 | `CONTEXT.md` lives at `docs/CONTEXT.md`; `CONTEXT-MAP.md` at the repository root only when multiple bounded contexts exist. |
| 7 | The stage starts with the full-repo scan gate (T-large); `osp-architecture-design` adds an explicit NFR sweep and a component-boundary map. |

## Architecture principles

| # | Principle | Source |
|---|---|---|
| 1 | **Decisions, not documents**: the architecture artifact is a set of binding invariants (`Binds` / `Prevents` / `Rule` / ADR), not a full design description. | OSP architecture |
| 2 | **Decision test**: write an invariant only when two lower units could choose incompatibly, the call is non-obvious, and it is a real trade-off; otherwise defer it. | OSP architecture |
| 3 | **Deep modules**: a small interface with a large implementation, at a clean seam; depth is leverage for callers and locality for maintainers; the deletion test; the interface is the test surface; one adapter is a hypothetical seam, two adapters make it real. | matt codebase-design |
| 4 | **Domain language first**: maintain a `CONTEXT.md` glossary; challenge fuzzy or overloaded terms; probe with concrete scenarios; cross-check the code; write an ADR only for hard-to-reverse, surprising, real trade-offs. | matt domain-modeling |
| 5 | **Sweep every structural dimension**: every dimension is decided, deferred, or an open question; a silent deployment, environment, or operations dimension is a failure. | OSP architecture |
| 6 | **NFR coverage and component boundaries**: cover every PRD NFR; produce a component-boundary map that prevents semantic conflicts when units are built in parallel. | BMAD architecture |
| 7 | **A prototype answers one question**: throwaway code; pick the logic or UI branch; trivial to run; no persistence and no polish; surface the state; capture the validated decision and the prototype as a primary source. | matt prototype |
| 8 | **UX is a behavioral contract**: elicit, do not impose; named protagonists; flows, states, interaction contracts, and an accessibility floor; every stated need lands on a surface. | BMAD UX + OSP UX |
| 9 | **The human owns one-way doors**: the agent presents options, trade-offs, and a recommendation; ADR acceptance is a client decision. | OSP + TRD |
| 10 | **Evidence before assertion**: brownfield work reads the real code and ratifies existing conventions; greenfield work verifies current versions and fit; never invent benchmarks or versions. | OSP architecture |
| 11 | **Record and propagate**: every surviving decision gets a stable `AD-n` and an ADR; inherited invariants are honored, never renumbered; PRD, Spec, UX, and TRD stay in sync. | OSP architecture |
| 12 | **Right-size by tier**: T-small does none; T-medium does codebase design and the architecture spine; T-large does the full stage. | OSP workflow |

## Skill split

### `osp-codebase-design`

Owns the deep-module vocabulary and the module/seam map.

- Reads: the confirmed problem definition, the full-repo scan, the active Specs,
  the real code.
- Produces:
  - `architecture.md` — a **Module & seam map** section (modules, interfaces,
    seams, adapters, allowed dependencies).
  - `conventions.md` — module/code rules and test-surface rules.
  - ADR for a non-obvious seam decision.
- Rules: depth is leverage + locality; the deletion test; the interface is the
  test surface; do not introduce a seam until two adapters make it real; keep
  the map at the altitude the TRD owns.
- Boundary: does not write the paradigm, NFR sweep, component-boundary map, or
  final architecture decision; those belong to `osp-architecture-design`.

### `osp-domain-modeling`

Owns the project glossary and the bounded-context map.

- Reads: the problem definition, PRD, UX flows, ADRs, the code.
- Produces:
  - `docs/CONTEXT.md` — glossary and bounded contexts; `CONTEXT-MAP.md` at the
    repository root only when multiple contexts exist.
  - `architecture.md` — a **Glossary / bounded contexts** section.
  - `conventions.md` — naming rules when the domain fixes them.
  - ADR for a hard-to-reverse domain decision.
- Rules: challenge terms that conflict with the glossary; sharpen fuzzy or
  overloaded language; probe with concrete scenarios; cross-check the code;
  offer an ADR only when the decision is hard to reverse, surprising, and a real
  trade-off.
- Boundary: `CONTEXT.md` is a glossary, not a spec or a scratch pad.

### `osp-architecture-design`

Owns the architecture spine and the decision.

- Inherits the existing `osp-architecture` spine procedure: create / update /
  validate; coaching or fast path; altitude; investigate; elicit the
  load-bearing calls; give each surviving decision an `AD-n` with `Binds`,
  `Prevents`, `Rule`, and a four-section ADR; write `architecture.md` and
  `conventions.md`; review; close.
- Adds:
  - an **NFR sweep** (see below);
  - a **component-boundary map** (components, responsibilities, allowed
    dependencies, data ownership, sync/async boundaries);
  - consumption of the scan, UX, domain, and codebase-design deltas.
- Produces: `architecture.md` (Paradigm, Invariants, Inherited invariants,
  Glossary/bounded contexts, Module & seam map, NFR coverage, Component map,
  Seed, Deferred, Open questions), `conventions.md`, and ADR(s).
- Boundary: the architect is the sole TRD writer; it merges the deltas produced
  by the other skills and never silently drops one.

### `osp-ux` (kept)

Stays the UX facilitator. It writes the PRD `user-flows.md` and `features.md`,
and produces TRD **delta proposals** for state ownership, boundaries, and fixed
visual/accessibility values. The architect merges those proposals into the TRD;
the UX designer does not edit `architecture.md` directly.

### `osp-prototype` (new)

Owns throwaway prototypes.

- Pick the branch first: a logic/state-model question or a UI question.
- Rules: throwaway from day one and clearly marked; trivial to run; no
  persistence by default; skip polish; surface the full relevant state after
  every action or variant switch.
- Branch: `prototype/<K>-<slug>`, out of `main`; never merge it to `main`.
- Capture: the validated decision goes to the TRD/ADR; the prototype stays on
  the throwaway branch as a primary source; leave a pointer in the Spec or TRD.
- Boundary: no production code, no tests beyond runnability, no architecture
  decision by itself.

### Retiring `osp-architecture`

Delete `skills/osp-architecture/SKILL.md` after migrating its content and
references. Update the architect role menu, `docs/README.md`, the Feature route
files, tests, and the plugin payload. No alias is kept; `osp-architecture-design`
is the new entry.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | full-repo scan | architect | `.osp/context/architecture-scan.md` + receipt | scan | No |
| 2 | UX contract | ux-designer | PRD `user-flows.md` / `features.md`; TRD delta proposals | commit | No |
| 3 | domain model | architect (`osp-domain-modeling`) | `docs/CONTEXT.md` + TRD glossary delta | commit | No |
| 4 | codebase design | architect (`osp-codebase-design`) | TRD module/seam map + conventions delta | commit | No |
| 5 | architecture design | architect (`osp-architecture-design`) | TRD spine + NFR sweep + component map + ADR(s) | commit | No |
| 6 | prototype (conditional) | engineer / architect (`osp-prototype`) | throwaway branch + validated decision in TRD/ADR | decision captured | No |
| 7 | review | reviewer | review verdict on ADR/TRD/UX/domain/codebase consistency | review | No |
| 8 | decision | client | One-way-door ticket; ADR accepted | decision | Yes |

- T-medium: steps 3–5 + review + decision; UX only when the work is
  user-visible; no full scan or prototype unless the item needs one.
- T-large: all steps; the scan is mandatory; UX is mandatory when the work is
  user-visible; prototypes only when a design question cannot be settled on
  paper.
- T-small: skip the stage.

## TRD touch matrix

| Skill | `architecture.md` | `conventions.md` | Other durable |
|---|---|---|---|
| `osp-codebase-design` | Module & seam map | Module/code/test-surface rules | ADR for a seam decision |
| `osp-domain-modeling` | Glossary / bounded contexts | Naming rules when fixed | `docs/CONTEXT.md`; ADR for a domain decision |
| `osp-architecture-design` | Paradigm / Invariants / Inherited / NFR / Component map / Seed / Deferred / Open | Architecture-level rules | ADR(s) |
| `osp-ux` | State ownership / boundaries (delta proposal) | Fixed visual/accessibility values | PRD `user-flows.md` / `features.md` |
| `osp-prototype` | The validated decision | None | Throwaway branch + pointer in the Spec/TRD |

- Every method produces a **TRD delta**. The architect merges the deltas in
  `osp-architecture-design`; the TRD has one writer.
- A delta that is not merged is an open question, never silently dropped.

## `CONTEXT.md`

Path: `docs/CONTEXT.md`.

```markdown
# Context

## Glossary
| Term | Definition | Avoid |
|---|---|---|

## Bounded contexts
<Only when the project has more than one; link each context's own CONTEXT.md.>
```

- `CONTEXT-MAP.md` at the repository root only when multiple contexts exist; it
  points to each context's file.
- `CONTEXT.md` is a glossary only: no implementation details, no spec, no
  scratch pad.
- Create it lazily, when the first term is resolved.

## NFR sweep

`osp-architecture-design` covers every NFR named by the PRD:

| Dimension | Question | Outcome |
|---|---|---|
| Performance | What latency/throughput must hold? | Rule, ADR, deferred, or open |
| Scalability | What growth must the design absorb? | Rule, ADR, deferred, or open |
| Reliability / availability | What failure is tolerated, and how is it detected? | Rule, ADR, deferred, or open |
| Security / privacy | What is the trust boundary and the data classification? | Rule, ADR, deferred, or open |
| Observability | What must be logged, measured, or traced? | Rule, ADR, deferred, or open |
| Deployment / environments | What runs where, and how is it promoted? | Rule, ADR, deferred, or open |
| Maintainability | What must stay replaceable or testable? | Rule, ADR, deferred, or open |
| Accessibility / i18n | What is the floor, and what is localized? | Rule, ADR, deferred, or open |
| Compliance | What regulation or contract binds the design? | Rule, ADR, deferred, or open |
| Cost | What cost envelope is binding? | Rule, ADR, deferred, or open |

A silent dimension is a failure; write `deferred` with a reason, or `open` with
what would settle it.

## Ownership and gates

- architect: architecture/ADR/TRD/`CONTEXT.md` structure and the final merge.
- ux-designer: UX contract and TRD delta proposals.
- PM: PRD; r-analyst: Spec; engineer: prototypes.
- reviewer: independent review of ADR/TRD/UX/domain/codebase consistency.
- client: one-way-door decisions and final architecture acceptance.
- No stage writes code; implementation belongs to the execution lane.

## Failure and stop rules

- Missing scan → block the stage for T-large.
- UX required but absent → block or record an open question; never invent flows.
- Domain term conflict → resolve in `CONTEXT.md` or record an open question.
- NFR dimension silent → mark deferred (with reason) or open (with what would
  settle it); never leave it unmentioned.
- ADR not accepted → the decision stage stays blocked; return to design.
- Prototype leaks into production code or is not trivial to run → reject it;
  the question remains open.
- Two writers on the TRD → the architect merges; one writer per file.
- No code changes in this stage.

## Implementation outline

- New skills: `osp-codebase-design`, `osp-domain-modeling`,
  `osp-architecture-design`, `osp-prototype` (English).
- Keep `osp-ux`; add the TRD delta-proposal rule.
- Delete `osp-architecture`; migrate its content and references:
  - `roles/architect/role.toml` menu and `roles/architect/SKILL.md`.
  - `docs/README.md` reading guide.
  - Feature route files: the architecture stage now runs UX → domain →
    codebase → architecture → prototype → review → decision; the full-repo scan
    remains the first step.
  - `tests/test_osp_routing.py` and any skill-count or reference test.
- Add `templates/context.md` for `docs/CONTEXT.md`.
- Rebuild the plugin after the Phase 4/5 work lands; do not package uncommitted
  Phase 5 work.
- Verification: skill front-matter/reference scan, docs index rebuild, no
  `## Handoff` sections, and `uv run pytest -q`.

## Design acceptance criteria

- [x] The 12 architecture principles are recorded with their sources.
- [x] The split of `osp-architecture` into three skills is explicit, including
      what each owns and what it must not do.
- [x] `osp-ux` and `osp-prototype` responsibilities are explicit.
- [x] The stage table (scan → UX → domain → codebase → architecture → prototype
      → review → decision) is explicit, including the tier behavior.
- [x] The TRD touch matrix names every section each method changes and the
      single-writer rule.
- [x] `docs/CONTEXT.md` path and format are explicit.
- [x] The NFR sweep and component-boundary map are explicit.
- [x] The old `osp-architecture` retirement and reference migration are listed.
- [x] Failure/stop rules and out-of-scope items are explicit.
- [x] All skill text will be English.

## Implementation evidence

- Commits: `413436d` (four architecture skills + CONTEXT template), `ee0aa70` (retire `osp-architecture` + reference updates), `31abba8` (Feature routes + README wiring).
- Tests: `uv run pytest -q` -> 143 passed.
- Skills: `osp-codebase-design`, `osp-domain-modeling`, `osp-architecture-design`, `osp-prototype` are English and have no Handoff section; `osp-ux` carries the TRD-delta rule.
- Retirement: `skills/osp-architecture/SKILL.md` deleted; architect menu, help, PRD, party-mode, UX, and routing test point at the new skills.
- Routes: T-medium runs the combined architecture stage; T-large runs UX → domain → codebase → architecture → prototype → review → decision after the scan gate.

## Out of scope

- Writing a specific project's architecture, UX, or code.
- BMAD `DESIGN.md` / `EXPERIENCE.md` files.
- Visual asset generation and Figma edits.
- The actual implementation of the new skills (tracked by a follow-up Spec).
- The Phase 4/5 workflow details owned by other sessions.
