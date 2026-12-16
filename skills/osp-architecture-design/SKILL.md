---
name: osp-architecture-design
description: '[Design & refactoring] Produce the architecture spine: paradigm, invariants, NFR coverage, component boundaries, and ADRs; the architect is the sole SAD/change-TRD writer. Not for module design or code.'
---

# OSP Architecture Design

Produce an architecture spine: the minimal consistency contract that keeps independently built units from diverging.

## Trigger

- Produce the architecture spine: paradigm, invariants, NFR coverage, component boundaries, and ADRs.
- Two units could be built incompatibly, or a feature touches an existing architecture and needs its invariants stated.
- No SAD exists yet (`docs/sad/index.md` missing): cold-start mode creates the full SAD from `templates/sad/` on any route, not only MVP.
- Not for module-interface design, domain vocabulary, UX flows, or code changes; skip for one small fix with no cross-unit choice.

## Procedure

The spine is a short consistency contract fixing only the invariants that keep independently built units from diverging — the design paradigm, boundary and dependency rules, how state is mutated, and who owns shared data. These are the calls a builder cannot read off compliant code. Everything structural (stack, tree, full data shape) is **seed**: true at cold-start, owned by the code once it exists; keep the seed minimal and lead with a named paradigm, which carries a whole model for free. This skill is the architecture stage's sole SAD/change-TRD writer: consume the full-repo scan, UX contract, domain model, and codebase-design delta, and merge their SAD/change-TRD deltas.

### Inputs

- Confirmed problem definition and the Spec; repository facts and `## Refactor brief` discovery for T-large work; active Specs and, for brownfield work, the real code.
- For an MVP, the greenfield recon, the living PRD, and the MVP scope instead of an existing codebase.
- The UX contract and its SAD/change-TRD delta proposals; `docs/CONTEXT.md` and the domain delta; the codebase-design module/seam delta.
- The living PRD overview and current phase document, if a PRD exists; an existing change TRD and the affected SAD views to extend.
- Read what you are given and inherit what is settled without re-deciding it; mark real gaps as open questions and never invent answers.

### Cold-start mode (missing SAD)

Whenever there is no SAD to extend (no `docs/sad/index.md`, on any route and including every MVP), use the canonical `templates/sad/` skeleton to create all twelve sections, `index.md`, and `views/data-and-state.md` at the product version (`VERSION` when present; `0.1.0` for a new MVP). Seed `09_architecture_decisions.md` with the architecture-baseline ADR and mark every section known / assumed / unknown. Do not invent facts the available recon or repo scan did not establish; an unknown stays an unknown with what would settle it. After this first version, the normal delta and update rules resume.

### The decision test

Before writing any invariant ask: if two units one level down built this independently, could they choose incompatibly? Fix it here only when the answer is yes, **and** the call is non-obvious, **and** it is a real trade-off; otherwise list it under Deferred.

### Output paths

- `docs/sad/05_building_block_view.md` — the spine; `docs/sad/08_crosscutting_concepts.md` — code rules engineers and reviewers treat as the baseline; `docs/sad/index.md` — navigation entry (in cold-start mode `docs/sad/` holds the full twelve-section skeleton).
- `docs/trd/<yyyy-mm-dd>-<change>.md` — a change-level technical requirement when the change needs one.
- `docs/adr/<yyyy-mm-dd>-<slug>.md` — one four-section ADR per non-obvious decision.
- Scaffold the SAD with `osp-sad` (one living directory; full SAD from `templates/sad/` in cold-start mode), the change TRD with `osp-trd`, and each ADR with `osp-adr`.

### Steps

1. **Determine the job and mode**: detect intent without quizzing — **create** (default), **update** an existing spine, or **validate** one. If a TRD exists for this target, offer to resume. Ask in one line before drafting: **coaching path** (default — open-ended questions pull decisions out of the client and push back where one is thin) or **fast path** (draft the whole spine with `[ASSUMPTION]` tags the client corrects). Unless the client clearly wants speed, coach; do not silently draft. Ask whether the spine is the only deliverable; if not, draw out purpose and audience. Match altitude to the artifact: a PRD with several features → the invariants they share; one feature → the invariants its Specs share.
2. **Investigate before deciding**: greenfield or beginner project — recommend a well-known current starter, verify its current version and fit before binding it. Brownfield — read enough real code to ratify the conventions already there rather than invent new ones; do not re-tell the client what the scan shows.
3. **Elicit and show the load-bearing calls**: use open questions ("how are you thinking about X?"), not a quiz; reserve a crisp either/or for a binary fork. The paradigm, stack or starter, and major boundaries are **shown, not silently made**: lay out the alternatives, say why you lean one way, then let the client choose. The rationale goes to the ADR, never the terse spine.
4. **Merge the incoming deltas**: take the UX, domain, and codebase-design SAD/change-TRD deltas; merge each into the right section; if a delta is incomplete or conflicts with another, record it as an open question. Never silently drop a delta.
5. **Record each surviving decision**: give it a stable `AD-n` id in adoption order; write `Binds` (what it constrains), `Prevents` (the divergence it stops), and `Rule` (one imperative sentence); write rationale, alternatives, and consequences into an ADR with exactly the template sections Context / Decision / Alternatives considered / Consequences. A decision that lives only in a diagram still gets an `AD-n` and an ADR. `[ADOPTED]` marks a decision the client or existing reality already settled.
6. **Write the SAD building-block view delta**: only the affected SAD sections; the SAD is a synthesis, not a competing architecture document. In cold-start mode (no SAD yet) create the full SAD from the template; in update mode write only the affected sections. Carry shape in diagrams, not prose; include only diagrams that convey structure, in valid mermaid. Sweep the whole breadth the altitude owns: every structural dimension must be decided, deferred, or an open question; a silent dimension (deployment and environments, infrastructure strategy, operations) is the failure, not a clean spine.

```markdown
### SAD view delta — <change title>
### Paradigm
<The named paradigm and the one sentence that makes it binding.>
### Invariants
| ID | Binds | Prevents | Rule | ADR |
|----|-------|----------|------|-----|
### Inherited invariants
<Parent AD ids and rules this work must honor, never renumbered.>
### Glossary / bounded contexts
<The domain delta.>
### Module & seam map
<The codebase-design delta.>
### NFR coverage
| Dimension | Requirement | Rule / ADR / deferred / open |
|---|---|---|
### Component map
<Components, responsibilities, allowed dependencies, data ownership, sync/async boundaries; a diagram only when it conveys structure.>
### Seed
<Tech choices, module map, the few key flows. Minimal; cite file paths.>
### Deferred
<Structural choices left to the code, each with why.>
### Open questions
<Decisions nobody can make yet; options and what would settle each.>
```

7. **NFR sweep**: cover every NFR named by the PRD — performance, scalability, reliability/availability, security/privacy, observability, deployment/environments, maintainability, accessibility/i18n, compliance, and cost. For each write a rule, an ADR, `deferred` with a reason, or `open` with what would settle it; a silent dimension is a failure.
8. **Component-boundary map**: list components and their responsibilities, the allowed dependency directions, the owner of each shared datum, and the sync/async boundaries. The map is the semantic-conflict prevention layer for parallel work.
9. **Write the SAD crosscutting-conventions delta**: fill Naming, Formatting & tooling, Prohibited, and Examples with rules the old-school baseline implies — basic readable syntax, no advanced constructs without cause, no renaming working variables, no defensive code nobody asked for. Use a good example and a bad counter-example.
10. **Review the spine**: read the reviewer package (`roles/reviewer/`), then check: every `AD-n` has Binds, Prevents, Rule, and a reachable ADR path; no placeholders, template comments, or unresolved `[ASSUMPTION]` tags; every cross-checked requirement in the current phase document lands somewhere or is deferred; no inherited invariant is contradicted (a new AD that weakens one is a conflict to surface, not a local override); every incoming delta is merged or recorded as an open question; every NFR and structural dimension is decided, deferred, or open. Apply the clear fixes yourself; under validate, report instead.
11. **Close**: share the paths and recommend the next step — break the work into Specs (`osp-spec`) and run `../osp-board/references/sprint-planning.md` for the readiness gate. The client decides the one-way doors and accepts the ADRs.

### Update rules

Resume from the existing change TRD, the affected SAD views, and their ADRs — the authority on what was decided. Keep `AD` ids stable: amend a Rule in place, add the next `AD-n`, never renumber or reuse a retired id. If an update overrides a PRD or Spec, offer to update that source too.

### Done and evidence

The change-level TRD and affected SAD view deltas exist at the scaffolded paths; in cold-start mode the full SAD skeleton exists at the product version (`0.1.0` for a new MVP) with every section marked known / assumed / unknown; every invariant is adopted, deferred, or open; every NFR and structural dimension is swept; every delta is merged; every non-obvious decision has a four-section ADR and the mandatory plain-language summary; the reviewer lens ran with findings resolved. Show the file paths, ADR list, NFR table, component map, and reviewer findings with their resolution.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Decision test: fix an invariant here only when two units could choose incompatibly, the call is non-obvious, and it is a real trade-off; otherwise record it under Deferred.
- Completeness sweep: every structural dimension and every PRD-named NFR is decided (`AD-n`), `deferred`, or `open`; no silent dimension.
- Review gate: reviewer package (`roles/reviewer/`) lens run; every `[ASSUMPTION]` resolved, every delta merged, no inherited invariant contradicted.
- Output: TRD, SAD view deltas, full SAD at the product version in cold-start mode, four-section ADR with plain-language summary per non-obvious decision.

## Stop

- The architect is the sole SAD/change-TRD writer; the other skills produce deltas.
- No product requirements or code changes here.
- Do not invent versions, benchmarks, or rationale; verify or mark unknown.
- No extra decks or explainers the client did not ask for.
- Never self-accept.
