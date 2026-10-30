---
name: osp-architecture
description: 'Work out and record the invariants that keep separately built parts of a system consistent, as a short architecture document plus code conventions. Use when the user says "create the architecture", "write the TRD", "architecture spine", or "create a solution design". Not for codebase indexing or module-improvement runs.'
---

# OSP Architecture

## Purpose

Produce an **architecture spine**: a short consistency contract fixing only the
invariants that keep independently built units from diverging — the design paradigm,
boundary and dependency rules, how state is mutated, who owns shared data. These are
the calls a builder cannot read off compliant code.

Everything structural (stack, tree, full data shape) is **seed**: true at cold-start,
owned by the code once it exists. Keep the seed minimal and lead with a named
paradigm; it carries a whole model for free.

## When to use / when not

Use when two units could be built incompatibly, or when a feature touches an existing
architecture and needs its invariants stated. Skip it for one small fix with no
cross-unit choice. Product requirements belong in `docs/prd/<...>/features.md`
(scaffold with `/osp-doc prd`), not here.

## Inputs

- `docs/prd/<yyyy-mm-dd>-<slug>/features.md` and `business.md` if a PRD exists.
- An existing TRD (`architecture.md`, `conventions.md`) to extend.
- Active Specs under `docs/specs/` and, for brownfield work, the real code.
- A raw idea, a sprawling design to distill, or one slice a feature touches.

Read what you are given and inherit what is settled without re-deciding it. Mark real
gaps as open questions; never invent answers.

## The decision test

Before writing any invariant, ask:

> If two units one level down built this independently, could they choose
> incompatibly? Fix it here only when the answer is yes, **and** the call is
> non-obvious, **and** it is a real trade-off. Otherwise list it under Deferred.

## Output paths

- `docs/trd/<yyyy-mm-dd>-<slug>/architecture.md` — the spine.
- `docs/trd/<yyyy-mm-dd>-<slug>/conventions.md` — code rules engineers and reviewers
  treat as the baseline.
- `docs/trd/<yyyy-mm-dd>-<slug>/index.md` — navigation entry.

Scaffold all three with `/osp-doc trd`; never invent a different path or naming
scheme. Each non-obvious decision also gets a full record at
`docs/adr/<yyyy-mm-dd>-<slug>.md` via `/osp-doc adr`.

## Procedure

### 1. Determine the job

Detect intent without quizzing: **create** (default), **update** an existing spine, or
**validate** one. If a TRD exists for this target, offer to resume from it.

### 2. Choose the working mode

Ask in one line, before drafting:

- **Coaching path** (default) — open-ended questions; you pull decisions out of the
  user and push back where one is thin.
- **Fast path** — you draft the whole spine with `[ASSUMPTION]` tags the user corrects.

Unless the user clearly wants speed, coach; do not silently draft. On the Fast path,
inferring and tagging is the job.

### 3. Fix the altitude and audience

Ask whether the spine is the only deliverable; if not, draw out purpose and audience
(a one-detail explainer for one team versus a non-technical vision piece). Purpose
right-sizes the document. Match altitude to the artifact: a PRD with several features →
the invariants they share; one feature → the invariants its Specs share.

### 4. Investigate before deciding

- Greenfield or beginner project: recommend a well-known current starter; verify its
  current version and fit on the web before binding it.
- Brownfield: read enough real code to ratify the conventions already there rather
  than invent new ones. Do not re-tell the user what the code scan shows.

### 5. Elicit and show the load-bearing calls

Elicit with open questions ("how are you thinking about X?"), not a quiz; reserve a
crisp either/or for a binary fork. The paradigm, stack or starter, and major boundaries
are **shown, not silently made**: lay out the alternatives, say why you lean one way,
then let the user choose. That rationale goes to the ADR, never the terse spine.

### 6. Record each surviving decision

- Give it a stable `AD-n` id, in adoption order.
- Write `Binds` (what it constrains), `Prevents` (the divergence it stops), and `Rule`
  (one imperative sentence).
- Write the rationale, alternatives, and consequences into an ADR with exactly the
  template sections: Context / Decision / Alternatives considered / Consequences.
- A decision that lives only in a diagram still gets an AD-n and an ADR.
- `[ADOPTED]` marks a decision the user or existing reality already settled.

### 7. Write `architecture.md`

Use this structure; delete every template comment and placeholder:

```markdown
# Architecture — <TRD title>

## Paradigm
<The named paradigm and the one sentence that makes it binding.>

## Invariants
| ID | Binds | Prevents | Rule | ADR |
|----|-------|----------|------|-----|

## Inherited invariants
<Parent AD ids and rules this work must honor, never renumbered.>

## Seed
<Tech choices, module map, the few key flows. Minimal; cite file paths.>

## Deferred
<Structural choices left to the code, each with why.>

## Open questions
<Decisions nobody can make yet; options and what would settle each.>
```

Carry shape in diagrams, not prose; include only diagrams that convey structure, in
valid mermaid. Sweep the whole breadth the altitude owns: every structural dimension
must be decided, deferred, or an open question. A silent dimension (deployment and
environments, infrastructure strategy, operations) is the failure, not a clean spine.

### 8. Write `conventions.md`

Fill Naming, Formatting & tooling, Prohibited, and Examples with rules the old-school
baseline implies: basic readable syntax, no advanced constructs without cause, no
renaming working variables, no defensive code nobody asked for. Use a good example and
a bad counter-example.

### 9. Review the spine

Load the reviewer card with `node scripts/roleloader.mjs load reviewer --json`, then
check:

- Every `AD-n` has Binds, Prevents, Rule, and a reachable ADR path.
- No placeholders, template comments, or unresolved `[ASSUMPTION]` tags.
- Every cross-checked requirement in `features.md` lands somewhere or is deferred.
- No inherited invariant is contradicted; a new AD that weakens one is a conflict to
  surface, not a local override.

Apply the clear fixes yourself; under validate, report instead.

### 10. Close

Share the paths and recommend the next step: break the work into Specs
(`/osp-doc spec`) and run `skills/osp-sprint-planning/SKILL.md` for the readiness gate.

## Update rules

Resume from the existing `architecture.md` and its ADRs — the authority on what was
decided. Keep `AD` ids stable: amend a Rule in place, add the next `AD-n`, never renumber
or reuse a retired id. If an update overrides a PRD or Spec, offer to update that source
too.

## Done and evidence

Done means `architecture.md` and `conventions.md` exist at the scaffolded paths; every
invariant is adopted, deferred, or open; every dimension is swept; every non-obvious
decision has a four-section ADR; and the reviewer lens ran with findings resolved.

Show the file paths, the ADR list, and the reviewer findings with their resolution.

## Boundaries

- No product requirements or code changes here.
- Do not invent versions, benchmarks, or rationale; verify or mark unknown.
- No extra decks or explainers the user did not ask for.

## Handoff

- Trae's native codebase index owns repo-wide code understanding; query it instead of re-deriving the structure.
- improve-codebase-architecture owns structural refactor proposals; consume its output rather than duplicating the analysis.
- Do not re-implement these capabilities inside OSP. If a required capability is unavailable, report `BLOCKED: missing <capability>`.
