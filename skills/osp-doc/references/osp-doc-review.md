---
name: osp-doc-review
description: 'Review all durable documents for inconsistency, self-contradiction, document-code conflict, stale references, and coverage gaps; check SAD-decision consistency and ADR plain-language summaries. Not for code review, security audit, or document editing.'
---

# OSP Doc Review

## Purpose

Review every durable document as a system, not as isolated files. Catch
cross-document inconsistency, internal contradiction, document-code conflict,
stale references, and coverage gaps before the client decides and after
propagation.

## When / When not

Use:

- before the architecture decision (pre-decision review);
- after propagation and before integrated acceptance (post-propagation
  review);
- on client request.

Do not use for code review (`osp-code-review`), a security audit, or document
editing.

## Inputs

- The parent Spec or Refactor Spec, SAD, ADR, and change-level TRD.
- The PRD, UX `user-flows.md` / `features.md`, Plan, and Algorithm Note.
- `docs/CONTEXT.md`, both READMEs, and the docs index.
- The scan artifacts and the repository at HEAD.

Gitignored `docs/research/` and `docs/intent/` notes are process inputs, not
review targets.

## Procedure

1. Build a document inventory: path, type, status, owner, last commit.
2. Run five lenses:
   - **Cross-document consistency** — the same term, decision, ID, status, or
     contract has one meaning across PRD, change TRD, ADR, Spec, UX, CONTEXT,
     Plan, Algorithm Note, README, docs index, and SAD. The SAD agrees with the
     latest accepted ADR/decision log; the latest decision wins, and a SAD text
     edit alone is not a decision.
   - **Internal contradiction** — a document contradicts itself, duplicates a
     decision, leaves an unresolved `[ASSUMPTION]`, has stale front-matter, has
     an ADR without the mandatory plain-language summary, or has a change TRD
     without SAD/ADR/Spec links.
   - **Document-code conflict** — sample every architectural assertion and
     verify it at `file:line`; report a mismatch with both locations.
   - **Stale references** — broken links, retired paths, superseded ADR IDs,
     change-TRD links, SAD decision-log entries, and docs-index events that no
     longer match the documents.
   - **Coverage** — every parent criterion, ADR rule, SAD view requirement, NFR
     dimension, and structural dimension is decided, deferred with an owner, or
     open.
3. Normalize findings: `id`, `lens`, `doc:line`, `conflict_with`,
   `trigger_condition`, `consequence`, `severity`, `proposed_resolution`.
4. Triage with the existing severity scale and route each finding to
   `decision_needed`, `patch`, or `defer`. The reviewer does not edit the
   documents; findings go to the producing role, then are re-checked.
5. Write `## Document review` in the parent Spec and the reviewer worklog. The
   section stays in the parent Spec; link to the document locations instead of
   duplicating them.

## Output shape

```markdown
## Document review

### Inventory
### Findings
- [ ] [DocReview][Blocker|High|Medium|Low][<lens>] <title> — <doc:line> — conflicts with <doc:line or file:line> — <consequence> — <resolution>
### Lenses run
### Verdict
```

## Outputs

- `## Document review` in the parent Spec.
- The reviewer worklog. No separate report.

## Gates

The design review gate: all lenses ran or a failed lens is recorded; no open
Blocker/High; every Medium is fixed or deferred with an owner; the SAD agrees
with the latest accepted decision and every ADR has the mandatory
plain-language summary.

## Failure and stop rules

- A missing document is an open question for the producing role.
- A failed lens is recorded, and the review is reported as incomplete rather
  than clean.
- A doc-code mismatch that cannot be verified is marked `maybe-false` with what
  would settle it.

## Done and evidence

Show the inventory, lenses run/failed, findings with verdicts, the re-check
result, the SAD/decision-log consistency, the ADR summary check, and the final
no-open-Blocker/High statement.

## Boundaries

- No code review, document edits, invented severity, or claim without a
  location.
- The reviewer does not edit the documents under review.
- No Handoff section; routing belongs to the role preflight and
  `.osp/capabilities.md`.
