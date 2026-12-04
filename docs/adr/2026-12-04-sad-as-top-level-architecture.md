---
id: adr-2026-12-04-sad-as-top-level-architecture
type: adr
work_item: K61
status: accepted
supersedes: null
owner: architect
created: 2026-12-04
---

# ADR: SAD as the Top-Level Architecture Document

## Context

Architecture truth is distributed across TRD 01–07, the ADRs, the README, and
the scripts. The TRD is doing two jobs: project-level system design and
change-level technical requirements. A new maintainer has no single, current,
versioned document to read first, and neither job has a clean authority boundary.

## Decision

1. Introduce a living **Software Architecture Document (SAD)** at `docs/sad/`
   as the current top-level architecture truth. It uses the arc42 9.1.3
   twelve-section skeleton plus OSP deep-dive views, Markdown + Mermaid, and a
   minimal front-matter of `type: sad` / `version` / `applies_to`.
2. Redefine **TRD** as a per-change technical requirement at
   `docs/trd/<date>-<change>.md`. Migrate TRD 01–07 into the SAD and archive the
   old directory; future TRDs are created per feature/bug change.
3. On conflict, the **latest architecture decision wins**: the latest accepted
   entry in the SAD decision log, with `supersedes` resolved to the chain tail.
   The SAD is a synthesis, not a decision source; a SAD text edit alone cannot
   override a decision.
4. The SAD is updated at write-back for architecture-relevant changes and is
   release-gated by `applies_to` matching the software version. It is not a
   `primary_doc` and does not participate in the done gate.
5. The SAD and software version are **0.3.1** in this change.

## Alternatives considered

- **SAD as a derived onboarding guide** — rejected: the user wants a normative
  top-level architecture document, not only an explanatory companion.
- **SAD generated from a structured source** — deferred: it would add a schema,
  generator, and validation before the content exists; manual Markdown is the
  v1 choice, with a view extension point for later DFDs.
- **Keep the project-level TRD and add a guide** — rejected: it preserves two
  competing architecture authorities and does not fix the TRD role confusion.
- **Version snapshots per release** — rejected: duplication and drift; one
  living SAD with git history and a release-version check is cheaper.

## Consequences

- Positive: one onboarding entry; clear document roles; a release check that
  prevents SAD drift; a stable place for later data-flow views.
- Negative / costs: the TRD migration and reference updates are substantial;
  the team must maintain the SAD and its decision log; the docs index and
  watchdog need SAD-aware handling; the version bump touches several sources.
- Follow-ups: add DFD/PlantUML views later; generate PDF/DOCX from Markdown if a
  deliverable requires it; run a content checklist during the TRD migration.
