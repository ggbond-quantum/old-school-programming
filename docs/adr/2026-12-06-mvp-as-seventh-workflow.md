---
id: adr-2026-12-06-mvp-as-seventh-workflow
type: adr
work_item: K71
status: accepted
supersedes: null
owner: architect
created: 2026-12-06
---

# ADR: MVP as the seventh OSP workflow

- Date: 2026-12-06
- Status: accepted

## Context

The six user-facing workflows — feature, bug, refactor, experiment,
architecture, and algorithm — all assume an existing codebase:

- `osp-triage` classifies a request into six types and routes it
  (`skills/osp-triage/SKILL.md` L21-L30, L87-L98).
- The workflow core lists the same six entries
  (`skills/osp-workflow/SKILL.md` L14-L26).
- The T-large Feature architecture lane opens with a full-repository scan and
  designs deltas against an existing SAD
  (`skills/osp-feature/routes/feature-architecture.md` L29-L45).
- The SAD templates describe a system that already exists
  (`templates/sad/`), and `osp_sad_check.py` expects the SAD version pair to
  match the target repository's `scripts/version.py`, falling back to the
  shipped OSP version (`scripts/osp_sad_check.py` L37-L48, L103-L110).
- `osp-help` explicitly forbids a seventh workflow
  (`skills/osp-help/SKILL.md` L44, L55).

There is therefore no path that creates a first product and its first SAD from
nothing. A new product is not a Feature: there is no code to change, no PRD, no
SAD, no test suite, and no version. It is not Architecture either: Architecture
writes a decision and delivers no product. The client's request is a distinct
work type — design an MVP, write its SAD, and deliver it.

Constraints: file-based state under `.osp/`; no server, database, console, or
terminal CLI; one parent branch with sequential commits and one merge;
beginner-first explanations; reuse the existing machinery; no new document
type.

## Decision

1. **A seventh user-facing workflow.** Add type `mvp`, family `delivery`, entry
   `osp-mvp`, menu `MV`, and one route
   `skills/osp-mvp/routes/mvp-greenfield.md`.
2. **Entry boundary.** The route is allowed only when `.osp/` exists, the
   repository has no runnable product code, and no accepted product SAD
   exists. Existing code routes to Feature; an existing product SAD routes to
   Feature or Bug; a decision with no product routes to Architecture. A
   prototype branch does not count as product code.
3. **Always T-large.** The existing Feature five-signal rubric already grades a
   new product as T-large (product scope, new subsystem, architecture
   uncertainty). No new size rubric is introduced; "minimum" is enforced by an
   MVP in/out scope list, not by weaker documents.
4. **Full T-large document set.** Living PRD (`docs/prd/`, six files), living
   SAD (`docs/sad/`, twelve sections + `index.md` + `views/data-and-state.md`),
   a full change TRD (chapter directory under `docs/trd/`), ADR(s) with the
   mandatory plain-language summary, parent and child Specs, and
   `docs/CONTEXT.md`. No new document type.
5. **Sixteen-stage route.** intake → problem definition → MVP scope →
   greenfield recon → UX (conditional) → domain model → initial codebase
   design → architecture bootstrap → design review → architecture decision →
   decomposition → child delivery → propagation → post-propagation review →
   integrated acceptance → writeback and close.
6. **Four client touches.** G1 framing (grill of at most six rounds, at most
   four questions per round, recorded in one framing ticket); G2 MVP in/out
   scope, success metric, and demo path; G3 architecture one-way doors
   (technology stack, storage, deployment, public contracts) plus the SAD
   `0.1.0` summary; G4 integrated acceptance and merge in one ticket. Grill
   rounds are dialogue inside G1, not separate gates; this accounting applies
   only to the MVP route and is recorded here.
7. **One foundation plus vertical slices.** `osp-decompose` produces exactly
   one foundation child and two to five vertical-slice child Features, six
   children at most. The foundation child runs first. Children are T-small or
   T-medium, commit sequentially on one parent branch, and are merged once.
8. **Modes, not new design skills.** `osp-architecture-scan` gains a
   `greenfield` mode (inventory of repository, documents, toolchain, external
   dependencies, reference implementations, constraints, and explicit
   unknowns; the receipt declares that no product code exists).
   `osp-codebase-design` gains a blank-slate mode (design initial modules and
   seams instead of analysing existing ones). `osp-architecture-design` gains
   a bootstrap mode (create the SAD from templates, seed the decision log,
   write the change TRD and ADRs). `osp-integrated-acceptance` gains an `mvp`
   mode (SAD/PRD consistency, clean-environment quickstart, evidence table).
   `osp-problem-definition`, `osp-domain-modeling`, `osp-ux` (conditional),
   `osp-doc-review`, `osp-decompose`, `osp-build`, `osp-implement-spec`,
   `osp-tdd`, `osp-propagate`, and `osp-merge` are reused unchanged.
9. **Project version from a root `VERSION` file.** The foundation child
   creates a root `VERSION` file at `0.1.0`. `osp_sad_check.py` reads the root
   `VERSION` first, then `scripts/version.py`, then the shipped OSP version.
   Every SAD and PRD file carries `version: 0.1.0` and `applies_to: 0.1.0`.
10. **MVP done.** The walking skeleton runs; every in-scope capability is
    demonstrable through a real entry point (CLI, HTTP, UI, or a library's
    public API, not only a test path); all tests pass; a clean environment
    follows the README quickstart in one attempt; the SAD and PRD agree with
    the implementation and both checks pass; no Blocker or High is open; the
    client runs the demo and accepts.

## Plain-language summary (mandatory, ≤ 150 words)

All six current workflows assume software already exists. If you want to build
a first product from nothing, none of them fits: Feature changes existing code,
Architecture only writes a decision, and a SAD is supposed to describe a system
that is already there. This decision adds a seventh workflow for that job. You
describe the product and its smallest useful scope; the agent writes the product
requirements and the first architecture document; you approve the key technical
choices once; then the work is split into a foundation plus a few small
features. You get a runnable, demonstrable MVP whose architecture document
matches the code, and later changes use the normal Feature or Bug paths. It
costs four decision points and a real architecture document, but it removes the
guesswork of starting from an empty repository.

## Alternatives considered

- **A Feature mode (`mode: greenfield`)** — rejected: the primary documents,
  gates, and done definition differ, and Feature presupposes existing behavior
  and a test suite.
- **Support brownfield SAD bootstrap (existing code, no SAD)** — rejected for
  this decision: it needs a full-repository scan and describes an existing
  system; it should be a separate future type or route.
- **Always T-large but drop the PRD** — rejected: SAD section 01 needs a
  product requirement source, and the MVP scope would have no durable home.
- **Drop the change TRD for the first MVP** — considered and rejected by the
  client: keep the full T-large document set for consistency.
- **One Spec with tickets (refactor style)** — rejected: MVP slices are
  user-visible capabilities and deserve child Features, per-slice acceptance,
  and parent/child board visibility.
- **A new `osp-greenfield-*` skill per stage** — rejected: three modes on
  existing skills are cheaper and keep the evidence chain intact.
- **A single-file SAD first** — rejected: `osp_sad_check.py` requires
  `docs/sad/index.md` and scans every file under `docs/sad/`; a partial SAD
  fails the release check.
- **Use the OSP plugin version for the new product's SAD** — rejected: a new
  product is not OSP 0.3.1; a language-neutral root `VERSION` file is correct.

## Consequences

- Positive: a first product and its SAD get a defined, evidence-based path; the
  six existing routes keep their behaviour; the T-large machinery is reused;
  the architecture document is consistent from day one.
- Negative / costs: a seventh workflow and menu; a sixteen-stage route; four
  modes on existing skills; changes to `osp_sad_check.py` and
  `osp_board.py`; the SAD, PRD, help, README, triage, and tests move from "six"
  to "seven"; the client makes four decisions.
- Follow-ups: implement the skill, route, modes, and wiring; add MVP route
  tests; update SAD 01/03/05/06/09/12, PRD `features.md`, `docs/README.md`, and
  `osp-help`; run a tabletop on a synthetic empty repository; separately fix
  the pre-existing `refactor` omission in `scripts/osp_board.py` TYPES (L38) as
  a Bug; rebuild the plugin after the parallel sessions land.

## Refs

- Six-workflow split:
  [2026-12-03-five-workflow-split.md](2026-12-03-five-workflow-split.md)
- Refactor as the sixth type:
  [2026-12-05-refactor-as-sixth-workflow.md](2026-12-05-refactor-as-sixth-workflow.md)
- SAD: [index.md](../sad/index.md), [05](../sad/05_building_block_view.md),
  [06](../sad/06_runtime_view.md), [09](../sad/09_architecture_decisions.md)
- Design Spec:
  [2026-12-06-mvp-workflow-design.md](../specs/2026-12-06-mvp-workflow-design.md)
