# OSP SAD

## Purpose

The living architecture document: the current architecture truth for this
software version. It synthesises accepted decisions; it is never a decision
source.

## When / When not

Use at MVP bootstrap to create the first full skeleton; in the architecture or
algorithm design stage after a decision or design delta is accepted; or on
client request for a consistency pass.

Do not use it for the design method (`osp-architecture-design`), the constraints
of one change (TRD), the rationale of a decision (ADR), or a dated copy.

## Inputs

- The accepted ADR(s) and the decision log.
- The change TRD and the scan artifacts.
- The code at HEAD, the domain glossary, and the current version from `VERSION`
  or `scripts/version.py`.

## Structure

The arc42 twelve-section skeleton plus the `views/` deep dives, with `index.md`
as the reading entry. Front-matter carries only `type: sad`, `version`, and
`applies_to`; the docs index infers everything else.

## Procedure

1. Confirm the decision or design delta. A SAD text edit alone is not a
   decision; a new decision is an ADR first.
2. Update the affected views and `09_architecture_decisions.md` in the same work
   item, so the log and the views never disagree.
3. Add one `## Revision history` row in `index.md`: version, date, summary,
   source.
4. Move `version` and `applies_to` only together with the software version, then
   run `python scripts/osp_sad_check.py`.
5. Keep superseded decisions in the log, newest first, with their ADR links.
6. Hand the result to `osp-doc-review`; fix or defer every Blocker/High.

## Outputs and gates

- `docs/sad/` with the updated views, decision log, and revision row; the
  version-pair check result and the worklog entry.
- The version pair equals the software version and `osp_sad_check` passes.
- The decision log names every accepted decision that touches the architecture;
  no view contradicts an accepted decision (a conflict resolves to the latest
  decision).

## Failure and stop rules

- A decision without an ADR: stop and write the ADR first.
- A version pair moved without the software version: revert it.
- A view updated without its decision-log row: not done.

## Done and evidence

Show the view diffs, the decision-log diff, the revision row, the
`osp_sad_check` output, and the docs-index rebuild.

## Boundaries

- No design method or architectural argument (`osp-architecture-design`), no
  per-change constraints (TRD), no decision rationale (ADR).
- Never a dated copy; one living directory only.
