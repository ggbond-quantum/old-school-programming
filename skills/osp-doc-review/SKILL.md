---
name: osp-doc-review
description: '[Testing & quality] Review the durable documents in scope as a system for cross-document consistency, internal contradiction, doc-code conflict, stale references, and coverage gaps. Not for code review, security audit, or document editing.'
---

# OSP Doc Review

Review the durable documents in scope as a system for cross-document consistency, internal contradiction, doc-code conflict, stale references, and coverage gaps.

## Trigger

- Before the architecture decision (pre-decision review), after propagation and
  before integrated acceptance (post-propagation review), or on client request.
- Scope is the parent document plus the documents linked to the same decision or
  change, and the project-wide documents that govern the same terms. Do not
  re-review unrelated documents; name a wider scope explicitly if the client
  wants one.
- Not for code review (`osp-code-review`), a security audit, or document
  editing.

## Procedure

1. Build an inventory of the documents in scope: path and kind; add type,
   status, owner, and last commit when the document declares them. An OSP
   front-matter document declares them; a plain Markdown document may not. Use
   the parent Spec or Refactor Spec when one exists, the documents it links
   (SAD views, ADRs, change TRDs, PRD documents, Algorithm Notes), project-wide
   documents that govern the same terms or decisions (`docs/CONTEXT.md`, the
   README files that exist, the docs index) when present, and the scan artifacts
   and repository at HEAD when the project has them.
2. A document type the project does not use is **not applicable**, not a
   finding. A document the scope requires but that cannot be found is an open
   question for the producing role. Gitignored research and intent notes are
   process inputs, not review targets.
3. Run five lenses:
   - **Cross-document consistency** — the same term, decision, ID, status, or
     contract has one meaning across the documents in scope. When the project
     has a SAD, it agrees with the latest accepted ADR/decision log; the
     latest decision wins, and a SAD text edit alone is not a decision.
   - **Internal contradiction** — a document contradicts itself, duplicates a
     decision, or leaves an unresolved `[ASSUMPTION]`. For documents that use
     the OSP templates, also check stale front-matter, an ADR without the
     mandatory plain-language summary, and a change TRD without SAD/ADR/Spec
     links.
   - **Document-code conflict** — sample the architectural assertions that
     affect the change or decision and verify them at `file:line`; report a
     mismatch with both locations.
   - **Stale references** — broken links, retired paths, superseded ADR IDs,
     change-TRD links, and SAD decision-log entries. Check docs-index events
     only when the project has a docs index.
   - **Coverage** — every criterion and rule defined by the parent document and
     its links is decided, deferred with an owner, or open. Do not invent SAD
     views, NFR dimensions, or structural dimensions the project does not use.
4. Normalize findings: `id`, `lens`, `doc:line`, `conflict_with`,
   `trigger_condition`, `consequence`, `severity`, `proposed_resolution`.
5. Triage with the existing severity scale and route each finding to
   `decision_needed`, `patch`, or `defer`. The reviewer does not edit the
   documents; findings go to the producing role, then are re-checked.
6. Write `## Document review` into the parent Spec when the project uses one;
   otherwise return the same section to the requesting role as the review
   record. Keep the section where it is written; link to document locations
   instead of duplicating them. Keep the reviewer worklog when the project
   keeps one; no separate report.

Output shape under `## Document review`:

- `### Inventory`
- `### Findings`
  - `- [ ] [DocReview][Blocker|High|Medium|Low][<lens>] <title> — <doc:line> — conflicts with <doc:line or file:line> — <consequence> — <resolution>`
- `### Lenses run`
- `### Verdict`

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Document-system rules for document types and indexes: `../osp-workflow/doc-system.md`.
- Design review gate: every applicable lens ran or a failed lens is recorded; no
  open Blocker/High; every Medium is fixed or deferred with an owner.
- The SAD/ADR checks apply only to documents that use those templates: the SAD
  agrees with the latest accepted decision, and every OSP ADR carries the
  plain-language summary. A document type the project does not use is recorded
  as not applicable, not as a pass or a failure.
- Done evidence: the inventory, lenses run/failed/not applicable, findings with
  verdicts, the re-check result, and the final no-open-Blocker/High statement.
  With a Spec, include its re-check result and the SAD/decision-log and
  ADR-summary checks; otherwise state that those checks are not applicable. The
  reviewer never edits the documents.

## Stop

- A document the scope requires but cannot be found is an open question for the
  producing role; a document type the project does not use is not applicable.
- A lens that cannot run is recorded as failed, and the review is reported as
  incomplete rather than clean; a lens with no applicable documents is recorded
  as not applicable and does not block.
- A doc-code mismatch that cannot be verified is marked `maybe-false` with what
  would settle it.
- No code review, document edits, invented severity, or claim without a
  location.
- Never self-accept.
