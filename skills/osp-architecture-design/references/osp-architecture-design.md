---
name: osp-architecture-design
description: 'Produce the architecture spine: paradigm, binding invariants, NFR coverage, component-boundary map, and ADRs that keep independently built units consistent. Consumes the scan, UX, domain, and codebase-design deltas; the architect is the sole SAD/change-TRD writer. In bootstrap mode, creates the first full SAD for an MVP from the templates. Not for module interface design, UX flows, or code changes.'
---

# OSP Architecture Design

## Purpose

Produce an **architecture spine**: a short consistency contract fixing only the
invariants that keep independently built units from diverging — the design
paradigm, boundary and dependency rules, how state is mutated, and who owns
shared data. These are the calls a builder cannot read off compliant code.

Everything structural (stack, tree, full data shape) is **seed**: true at
cold-start, owned by the code once it exists. Keep the seed minimal and lead
with a named paradigm; it carries a whole model for free.

This skill is the architecture stage's sole SAD/change-TRD writer. It consumes the
full-repo scan, the UX contract, the domain model, and the codebase-design
delta, and merges their SAD/change-TRD deltas.

## When / When not

Use when two units could be built incompatibly, or when a feature touches an
existing architecture and needs its invariants stated. Skip it for one small fix
with no cross-unit choice.

Not for module-interface design (`osp-codebase-design`), domain vocabulary
(`osp-domain-modeling`), UX flows (the PRD phase documents), or code changes.

## Bootstrap mode (MVP)

When the board row's type is `mvp`, there is no existing SAD to extend. Use the
canonical `templates/sad/` skeleton to create all twelve sections, `index.md`,
and `views/data-and-state.md` at the product version (`0.1.0`). Seed
`09_architecture_decisions.md` with the MVP architecture-baseline ADR and mark
every section known / assumed / unknown. Do not invent facts the greenfield
recon did not establish; an unknown stays an unknown with what would settle it.
After this first version, the normal delta and update rules resume.

## Inputs

- The confirmed problem definition and the Spec.
- The repository facts and `## Refactor brief` discovery for T-large work.
- For an MVP, the greenfield recon, the living PRD, and the MVP scope instead
  of an existing codebase.
- The UX contract and its SAD/change-TRD delta proposals.
- `docs/CONTEXT.md` and the domain delta.
- The codebase-design module/seam delta.
- The living PRD overview and current phase document, if a PRD exists.
- An existing change TRD and the affected SAD views to extend.
- Active Specs and, for brownfield work, the real code.

Read what you are given and inherit what is settled without re-deciding it. Mark
real gaps as open questions; never invent answers.

## The decision test

Before writing any invariant, ask:

> If two units one level down built this independently, could they choose
> incompatibly? Fix it here only when the answer is yes, **and** the call is
> non-obvious, **and** it is a real trade-off. Otherwise list it under Deferred.

## Output paths

- `docs/sad/05_building_block_view.md` — the spine.
- `docs/sad/08_crosscutting_concepts.md` — code rules engineers and reviewers
  treat as the baseline.
- `docs/sad/index.md` — navigation entry.
- `docs/sad/` — the full twelve-section skeleton in bootstrap mode.
- `docs/trd/<yyyy-mm-dd>-<change>.md` — a change-level technical requirement
  when the change needs one.
- `docs/adr/<yyyy-mm-dd>-<slug>.md` — one four-section ADR per non-obvious
  decision.

Scaffold the SAD with `osp-sad` (one living directory); in bootstrap mode,
create the full SAD from `templates/sad/`. Scaffold a change TRD with
`osp-trd`; scaffold each ADR with `osp-adr`.

## Procedure

### 1. Determine the job

Detect intent without quizzing: **create** (default), **update** an existing
spine, or **validate** one. If a TRD exists for this target, offer to resume.

### 2. Choose the working mode

Ask in one line, before drafting:

- **Coaching path** (default) — open-ended questions; pull decisions out of the
  client and push back where one is thin.
- **Fast path** — draft the whole spine with `[ASSUMPTION]` tags the client
  corrects.

Unless the client clearly wants speed, coach; do not silently draft.

### 3. Fix the altitude and audience

Ask whether the spine is the only deliverable; if not, draw out purpose and
audience. Match altitude to the artifact: a PRD with several features → the
invariants they share; one feature → the invariants its Specs share.

### 4. Investigate before deciding

- Greenfield or beginner project: recommend a well-known current starter;
  verify its current version and fit before binding it.
- Brownfield: read enough real code to ratify the conventions already there
  rather than invent new ones. Do not re-tell the client what the scan shows.

### 5. Elicit and show the load-bearing calls

Elicit with open questions ("how are you thinking about X?"), not a quiz;
reserve a crisp either/or for a binary fork. The paradigm, stack or starter, and
major boundaries are **shown, not silently made**: lay out the alternatives, say
why you lean one way, then let the client choose. The rationale goes to the ADR,
never the terse spine.

### 6. Merge the incoming deltas

Take the UX, domain, and codebase-design SAD/change-TRD deltas. Merge each into the right
section; if a delta is incomplete or conflicts with another, record it as an
open question. Never silently drop a delta.

### 7. Record each surviving decision

- Give it a stable `AD-n` id, in adoption order.
- Write `Binds` (what it constrains), `Prevents` (the divergence it stops), and
  `Rule` (one imperative sentence).
- Write the rationale, alternatives, and consequences into an ADR with exactly
  the template sections: Context / Decision / Alternatives considered /
  Consequences.
- A decision that lives only in a diagram still gets an `AD-n` and an ADR.
- `[ADOPTED]` marks a decision the client or existing reality already settled.

### 8. Write the SAD building-block view delta

Write only the affected SAD sections; the SAD is a synthesis, not a competing
architecture document. In bootstrap mode, create the full SAD from the
template instead; in update mode, write only the affected sections.

```markdown
# SAD view delta — <change title>

## Paradigm
<The named paradigm and the one sentence that makes it binding.>

## Invariants
| ID | Binds | Prevents | Rule | ADR |
|----|-------|----------|------|-----|

## Inherited invariants
<Parent AD ids and rules this work must honor, never renumbered.>

## Glossary / bounded contexts
<The domain delta.>

## Module & seam map
<The codebase-design delta.>

## NFR coverage
| Dimension | Requirement | Rule / ADR / deferred / open |
|---|---|---|

## Component map
<Components, responsibilities, allowed dependencies, data ownership,
sync/async boundaries; a diagram only when it conveys structure.>

## Seed
<Tech choices, module map, the few key flows. Minimal; cite file paths.>

## Deferred
<Structural choices left to the code, each with why.>

## Open questions
<Decisions nobody can make yet; options and what would settle each.>
```

Carry shape in diagrams, not prose; include only diagrams that convey structure,
in valid mermaid. Sweep the whole breadth the altitude owns: every structural
dimension must be decided, deferred, or an open question. A silent dimension
(deployment and environments, infrastructure strategy, operations) is the
failure, not a clean spine.

### 9. NFR sweep

Cover every NFR named by the PRD: performance, scalability, reliability/
availability, security/privacy, observability, deployment/environments,
maintainability, accessibility/i18n, compliance, and cost. For each, write a
rule, an ADR, `deferred` with a reason, or `open` with what would settle it.
A silent dimension is a failure.

### 10. Component-boundary map

List the components and their responsibilities, the allowed dependency
directions, the owner of each shared datum, and the sync/async boundaries.
The map is the semantic-conflict prevention layer for parallel work.

### 11. Write the SAD crosscutting-conventions delta

Fill Naming, Formatting & tooling, Prohibited, and Examples with rules the
old-school baseline implies: basic readable syntax, no advanced constructs
without cause, no renaming working variables, no defensive code nobody asked
for. Use a good example and a bad counter-example.

### 12. Review the spine

Read the reviewer package (`roles/reviewer/`), then check:

- Every `AD-n` has Binds, Prevents, Rule, and a reachable ADR path.
- No placeholders, template comments, or unresolved `[ASSUMPTION]` tags.
- Every cross-checked requirement in the current phase document lands somewhere or is
  deferred.
- No inherited invariant is contradicted; a new AD that weakens one is a
  conflict to surface, not a local override.
- Every incoming delta is merged or recorded as an open question.
- Every NFR dimension and structural dimension is decided, deferred, or open.

Apply the clear fixes yourself; under validate, report instead.

### 13. Close

Share the paths and recommend the next step: break the work into Specs
(`osp-spec`) and run `skills/osp-board/references/osp-sprint-planning.md` for the readiness
gate. The client decides the one-way doors and accepts the ADRs.

## Update rules

Resume from the existing change TRD, the affected SAD views, and their ADRs —
the authority on what was decided. Keep `AD` ids stable: amend a Rule in place,
add the next `AD-n`, never renumber or reuse a retired id. If an update
overrides a PRD or Spec, offer to update that source too.

## Done and evidence

Done means the change-level TRD and the affected SAD view deltas exist at the
scaffolded paths; in bootstrap mode, the full SAD skeleton exists at `0.1.0`
with every section marked known / assumed / unknown; every invariant is
adopted, deferred, or open; every NFR and structural dimension is swept; every
delta is merged; every non-obvious decision has a four-section ADR and the
mandatory plain-language summary; and the reviewer lens ran with findings
resolved.

Show the file paths, the ADR list, the NFR table, the component map, and the
reviewer findings with their resolution.

## Boundaries

- The architect is the sole SAD/change-TRD writer; the other skills produce deltas.
- No product requirements or code changes here.
- Do not invent versions, benchmarks, or rationale; verify or mark unknown.
- No extra decks or explainers the client did not ask for.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.
