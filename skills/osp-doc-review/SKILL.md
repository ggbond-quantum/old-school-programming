---
name: osp-doc-review
description: '[Testing & quality] Review the durable documents in scope as a system for cross-document consistency, internal contradiction, doc-code conflict, stale references, and coverage gaps. Not for code review, security audit, or document editing.'
---

# OSP Doc Review

Review the durable documents in scope as one system, not file by file.

## Trigger

- Before the architecture decision (pre-decision), after propagation and
  before integrated acceptance (post-propagation), or on client request.
- Scope: the parent document, the documents linked to the same decision or
  change, and project-wide documents governing the same terms; name a wider
  scope explicitly. Do not re-review unrelated documents.
- Not for code review (`osp-code-review`), a security audit, or document
  editing.

## Procedure

1. Inventory: path and kind; type, status, owner, last commit when declared
   (OSP front-matter). Include the parent Spec or Refactor Spec and its links
   (SAD views, ADRs, change TRDs, PRD documents, Algorithm Notes),
   project-wide documents for the same terms (`docs/CONTEXT.md`, existing
   READMEs, docs index), and scan artifacts and the repository at HEAD when
   present.
2. Unused document types are **not applicable**, not findings; a missing
   required document is an open question for the producing role. Gitignored
   research/intent notes are process inputs, not review targets.
3. Run five lenses:
   - **Cross-document consistency** — one meaning per term, decision, ID,
     status, or contract across the scope. The SAD agrees with the
     latest accepted ADR/decision log; the latest decision wins — a SAD text
     edit alone is not a decision.
   - **Internal contradiction** — self-contradiction, duplicated decisions,
     unresolved `[ASSUMPTION]`; for OSP templates also stale front-matter, an
     ADR without the mandatory plain-language summary, a change TRD without
     SAD/ADR/Spec links.
   - **Document-code conflict** — sample the architectural assertions that
     affect the change, verify at `file:line`, report both locations.
   - **Stale references** — broken links, retired paths, superseded ADR IDs,
     change-TRD links, SAD decision-log entries; docs-index events only when
     the project has a docs index.
   - **Coverage** — every criterion and rule from the parent and its links is
     decided, deferred with an owner, or open. Do not invent SAD views, NFR
     dimensions, or structural dimensions the project does not use.
4. Normalize findings: `id`, `lens`, `doc:line`, `conflict_with`,
   `trigger_condition`, `consequence`, `severity`, `proposed_resolution`.
5. Triage with the severity scale in `../osp-workflow/review.md` ("Severity
   and response") into `decision_needed`, `patch`, or `defer`. The reviewer
   does not edit documents; findings go to the producing role, then are
   re-checked.
6. Write `## Document review` into the parent Spec, or return the section to
   the requesting role. Link to document locations instead of duplicating
   them; keep the reviewer worklog when the project keeps one; no separate
   report.

Output shape under `## Document review`:

- `### Inventory`
- `### Findings`
  - `- [ ] [DocReview][Blocker|High|Medium|Low][<lens>] <title> — <doc:line> — conflicts with <doc:line or file:line> — <consequence> — <resolution>`
- `### Lenses run`
- `### Verdict`

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Document-system rules for document types and indexes:
  `../osp-workflow/doc-system.md`.
- Every applicable lens ran or its failure is recorded; no open Blocker/High;
  every Medium fixed or deferred with an owner. SAD/ADR checks apply only to
  documents using those templates; unused types are not applicable.
- Done evidence: inventory, lenses run/failed/not applicable, findings with
  verdicts, re-check result, no open Blocker/High; with a Spec include the
  SAD/decision-log and ADR-summary checks, else state not applicable.

## Stop

- A lens that cannot run is failed and the review incomplete, not clean; a
  lens with no applicable documents is not applicable and does not block.
- An unverifiable doc-code mismatch is `maybe-false` with what would settle it.
- No code review, document edits, invented severity, or claim without a
  location.
- Never self-accept.