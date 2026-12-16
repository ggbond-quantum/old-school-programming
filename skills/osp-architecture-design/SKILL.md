---
name: osp-architecture-design
description: '[Design & refactoring] Produce the architecture spine: paradigm, invariants, NFR coverage, component boundaries, and ADRs; the architect is the sole SAD/change-TRD writer. Not for module design or code.'
---

# OSP Architecture Design

The spine is a short consistency contract: only invariants that keep
independently built units from diverging — paradigm, boundaries, state
mutation, data ownership. Structural detail is **seed**, owned by the code.
Lead with a named paradigm. Sole SAD/change-TRD writer; others send deltas.

## Trigger

- Two units could be built incompatibly, or a feature touches an existing
  architecture; no SAD yet (`docs/sad/index.md` missing) → cold-start, any
  route.
- Not for module interfaces, domain vocabulary, UX flows, or code; skip for
  one small fix with no cross-unit choice.

## Procedure

### Inputs

Confirmed problem definition and Spec; repo facts and `## Refactor brief`
for T-large; real code for brownfield; for an MVP the greenfield recon,
living PRD, and MVP scope instead. Plus the UX contract, `docs/CONTEXT.md`
domain delta, module/seam delta, PRD overview and phase document, existing
TRD and SAD views. Inherit what is settled; gaps become open questions.

### Cold-start mode (missing SAD)

No `docs/sad/index.md` on any route (including every MVP): create all twelve
sections, `index.md`, and `views/data-and-state.md` from `templates/sad/` at
the product version (`VERSION` when present; `0.1.0` for a new MVP). Seed
`09_architecture_decisions.md` with the baseline ADR; mark every section
known / assumed / unknown; unknowns keep what settles them. Deltas resume.

### The decision test

Fix an invariant only when two units below could choose incompatibly, the
call is non-obvious, and it is a real trade-off; otherwise list it Deferred.

### Steps
1. Detect the job: create (default), update, or validate; offer to resume an
   existing TRD. Ask in one line: coaching path (default — open questions
   pull decisions from the client) or fast path (full draft, `[ASSUMPTION]`
   tags). Altitude: several features → shared invariants; one → its Specs'.
2. Investigate first: greenfield — recommend a current well-known starter,
   verify version and fit; brownfield — read real code, ratify conventions.
   Show load-bearing calls (paradigm, stack, boundaries) with alternatives
   and a lean; the client chooses. Rationale goes to the ADR, not the spine.
3. Merge the UX, domain, and codebase-design deltas into the right sections;
   incomplete or conflicting deltas become open questions, never dropped.
4. Record each decision: stable `AD-n` id in adoption order; `Binds`,
   `Prevents`, `Rule` (one imperative sentence); rationale, alternatives,
   consequences in an ADR (Context / Decision / Alternatives considered /
   Consequences). Diagram-only calls too. `[ADOPTED]` marks settled calls.
5. Write the SAD building-block delta (template below); cold-start creates
   the full SAD. Shape lives in valid mermaid diagrams. Every structural
   dimension is decided, deferred, or open — silence is the failure.
```markdown
### SAD view delta — <change title>
### Paradigm — <named paradigm; the sentence that makes it binding>
### Invariants
| ID | Binds | Prevents | Rule | ADR |
### Inherited invariants — <parent AD ids and rules, never renumbered>
### Glossary / bounded contexts — <domain delta>
### Module & seam map — <codebase-design delta>
### NFR coverage
| Dimension | Requirement | Rule / ADR / deferred / open |
### Component map — <responsibilities, dependencies, data ownership, sync/async>
### Seed — <tech choices, module map, key flows; cite file paths>
### Deferred — <choices left to the code, each with why>
### Open questions — <undecided calls; options and what settles each>
```

6. NFR sweep: every PRD-named NFR (performance, scalability, reliability,
   security/privacy, observability, deployment, maintainability, a11y/i18n,
   compliance, cost) gets a rule, ADR, `deferred` with reason, or `open`.
   Map components: responsibilities, dependencies, data owners, sync/async.
7. Conventions delta: Naming, Formatting & tooling, Prohibited, Examples —
   readable basic syntax, no uncaused advanced constructs, no renaming
   working variables, no unrequested defensive code; one good, one bad example.
8. Review with `roles/reviewer/`: every `AD-n` has Binds/Prevents/Rule and a
   reachable ADR; no placeholders or unresolved `[ASSUMPTION]`; every phase
   requirement lands or is deferred; no inherited invariant contradicted;
   every delta merged; every dimension swept. Validate mode reports only.
9. Close: share paths; recommend Specs (`osp-spec`) and
   `../osp-board/references/sprint-planning.md`. The client accepts the ADRs.

Outputs: `docs/sad/05_building_block_view.md`,
`docs/sad/08_crosscutting_concepts.md`, `docs/sad/index.md`,
`docs/trd/<yyyy-mm-dd>-<change>.md`, `docs/adr/<yyyy-mm-dd>-<slug>.md`;
scaffold via `osp-sad`, `osp-trd`, `osp-adr`.

### Update rules

Resume from the TRD, affected views, and ADRs. `AD` ids stay stable: amend
in place, never renumber. Overriding a PRD/Spec? Offer to update it too.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Decision test and completeness sweep as above; no silent dimension.
- Reviewer lens run; every `[ASSUMPTION]` resolved, every delta merged, no
  inherited invariant contradicted.
- Done evidence: TRD/SAD delta paths (cold-start: full marked skeleton), ADR
  list with plain-language summaries, NFR table, component map, findings.

## Stop

- Only this skill writes the SAD/change-TRD; other skills produce deltas.
- No product requirements or code changes here.
- Do not invent versions, benchmarks, or rationale; verify or mark unknown.
- No extra decks or explainers the client did not ask for.
- Never self-accept.