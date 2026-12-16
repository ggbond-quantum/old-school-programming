---
name: osp-sad
description: '[Design & refactoring] Maintain the living SAD: the arc42 skeleton and views, the version pair tied to the software version, the decision log, and the revision history. Not for design methods, a change TRD, or an ADR.'
---

# OSP SAD

The living SAD: arc42 skeleton and views, version pair tied to the software
version, decision log, revision history.

## Trigger

- Create when no SAD exists (cold-start, any route) or the first architecture
  decision needs a home; update in the architecture/algorithm design stage
  after a decision or design delta is accepted, or on a client-requested
  consistency pass.
- Not for the design method (`osp-architecture-design`), a change TRD, or an
  ADR.

## Procedure

1. Confirm the decision or design delta. A SAD edit alone is not a decision;
   a new decision is an ADR first. The SAD synthesises accepted decisions,
   never sources them.
2. Read the accepted ADR(s) and decision log; the change TRD and scan
   artifacts; code at HEAD, the domain glossary, and the current version
   from `VERSION` or `scripts/version.py`.
3. Keep the arc42 twelve-section skeleton plus `views/` deep dives, with
   `index.md` as the reading entry. Front-matter carries only `type: sad`,
   `version`, `applies_to`; the docs index infers the rest.
4. Update the affected views and `09_architecture_decisions.md` in the same
   work item so log and views never disagree.
5. Add one `## Revision history` row in `index.md`: version, date, summary,
   source.
6. Move `version` and `applies_to` only with the software version; the
   version pair is enforced by `scripts/osp_sad_check.py`.
7. Superseded decisions stay in the log, newest first, with ADR links.
8. Hand the result to `osp-doc-review`; fix or defer every Blocker/High.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Document-system contract: `../osp-workflow/doc-system.md`.
- Version pair equals the software version; `osp_sad_check` passes.
- The log names every accepted architecture decision; no view contradicts
  one (a conflict resolves to the latest decision).
- Done evidence: view diffs, decision-log diff, revision row,
  `osp_sad_check` output, docs-index rebuild.

## Stop

- A decision without an ADR: write the ADR first.
- A version pair moved without the software version: revert it.
- A view updated without its decision-log row: not done.
- No design method (`osp-architecture-design`), per-change constraints
  (TRD), or decision rationale (ADR).
- Never a dated copy; one living directory only.
- Never self-accept.