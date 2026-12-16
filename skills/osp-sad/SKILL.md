---
name: osp-sad
description: '[Design & refactoring] Maintain the living SAD: the arc42 skeleton and views, the version pair tied to the software version, the decision log, and the revision history. Not for design methods, a change TRD, or an ADR.'
---

# OSP SAD

Maintain the living SAD: the arc42 skeleton and views, the version pair tied to the software version, the decision log, and the revision history.

## Trigger

- Create it when no SAD exists yet (cold-start on any route), or when the
  first architecture decision needs a home; update it in the architecture or
  algorithm design stage, after a
  decision or design delta is accepted, or on client request for a consistency
  pass.
- Not for the design method itself (`osp-architecture-design`), a change TRD,
  or an ADR.

## Procedure

1. Confirm the decision or design delta. A SAD text edit alone is not a
   decision; a new decision is an ADR first. It synthesises accepted decisions
   and is never a decision source.
2. Read the inputs: the accepted ADR(s) and the decision log; the change TRD
   and the scan artifacts; the code at HEAD, the domain glossary, and the
   current version from `VERSION` or `scripts/version.py`.
3. Keep the structure: the arc42 twelve-section skeleton plus the `views/` deep
   dives, with `index.md` as the reading entry. Front-matter carries only
   `type: sad`, `version`, and `applies_to`; the docs index infers everything
   else.
4. Update the affected views and `09_architecture_decisions.md` in the same
   work item, so the log and the views never disagree.
5. Add one `## Revision history` row in `index.md`: version, date, summary,
   source.
6. Move `version` and `applies_to` only together with the software version,
   then run `python scripts/osp_sad_check.py`.
7. Keep superseded decisions in the log, newest first, with their ADR links.
8. Hand the result to `osp-doc-review`; fix or defer every Blocker/High.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Document-system rules for the SAD skeleton and version pair: `../osp-workflow/doc-system.md`.
- Outputs: `docs/sad/` with the updated views, decision log, and revision row;
  the version-pair check result and the worklog entry.
- The version pair equals the software version and `osp_sad_check` passes.
- The decision log names every accepted decision that touches the architecture;
  no view contradicts an accepted decision (a conflict resolves to the latest
  decision).
- Done evidence: the view diffs, the decision-log diff, the revision row, the
  `osp_sad_check` output, and the docs-index rebuild.

## Stop

- A decision without an ADR: stop and write the ADR first.
- A version pair moved without the software version: revert it.
- A view updated without its decision-log row: not done.
- No design method or architectural argument (`osp-architecture-design`), no
  per-change constraints (TRD), no decision rationale (ADR).
- Never a dated copy; one living directory only.
- Never self-accept.
