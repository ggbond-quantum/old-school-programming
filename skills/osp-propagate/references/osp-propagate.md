# OSP Propagate

## Purpose

Update the living documents and indexes after child delivery or a decision so
the repository remains consistent. The architect writes here (the sole-writer
rule is owned by `osp-architecture-design`); the SAD is
a synthesis, not a decision source.

## When / When not

Use after children are delivered and before integrated acceptance; also after a
decision that changes durable documents.

Update only the document types the project uses and the change affects. A
document type the project does not use is not applicable; do not create one just
to satisfy this skill.

Do not use for a one-off typo fix or a document review (use `osp-doc-review`).

## Inputs

- The parent Spec, SAD, ADR, and change-level TRD.
- The docs index, module map, README, and `docs/CONTEXT.md`.
- Child Specs and child commits.

## Procedure

1. Inventory the changed decisions, behavior, and structure from the child
   commits and Specs.
2. Update the change-level TRD (`docs/trd/<date>-<change>.md`,
   `templates/trd/`) and its links to the SAD/ADR/Spec. A new decision
   becomes a new ADR; never rewrite a decided ADR in place.
3. Update `docs/CONTEXT.md` terms when the project has that file; update the
   PRD/UX only when behavior changed and those documents exist.
4. Update the README and `docs/README.md` sections; refresh the module map with
   `/osp-init` (or `python scripts/osp_init.py`) when the structure changed.
5. Update the affected SAD views and `docs/sad/09_architecture_decisions.md`
   where the project uses them. The SAD is a synthesis: a new decision becomes
   an ADR first. If the SAD version pair moved, run
   `python scripts/osp_sad_check.py`; otherwise record "no version change".
6. When the project has a docs index, rebuild and check
   `.osp/docs/index.jsonl` with `python scripts/osp_docs_index.py rebuild` and
   `check`; the index is derived from document front-matter.
7. Run the stale-reference sweep on the changed documents and their links:
   broken links, retired paths, old IDs, and duplicate decisions.
8. Record `## Propagation` in the parent Spec and the worklog. Hand the result
   to `osp-doc-review` for the post-propagation check.

## Output shape

```markdown
## Propagation

- Change TRD: <path or "none">
- SAD views: <paths or "no architecture change">
- Decision log: <updated | no change>
- Docs index: <rebuild result>
- Stale references: <clean | recorded>
```

## Outputs

- Updated change TRD, SAD views/decision log, durable documents, docs index,
  module map, and a `## Propagation` section.

## Gates

The propagation gate: changed documents are committed, the change-level TRD
and SAD views/decision log are current where the project uses them, the SAD
check passed when the version pair moved, the docs index is rebuilt where the
project has one, the stale-reference sweep is clean or recorded, and one writer
per file holds.

## Failure and stop rules

- A new decision is an ADR, not a silent change-TRD or SAD edit.
- A missing document is created through its type skill (`osp-prd`, `osp-trd`,
  `osp-sad`, `osp-adr`, `osp-spec`) only when the document type is
  required; otherwise it is an open question.
- A structure change that cannot be refreshed is recorded as skipped with the
  reason.

## Done and evidence

Show the document diff, change-TRD diff, SAD view/decision-log diff, docs-index
output, stale-reference sweep, module-map refresh, and worklog.

## Boundaries

- No new decisions disguised as propagation, source changes, or ADR rewrites.
- No per-feature document copies.
