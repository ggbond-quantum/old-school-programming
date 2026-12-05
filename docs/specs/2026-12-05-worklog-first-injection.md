---
id: spec-2026-12-05-worklog-first-injection
type: spec
work_item: K65
status: accepted
supersedes: null
owner: architect
created: 2026-12-05
---

# Spec: Worklog-first context injection

- Date: 2026-12-05
- Status: accepted
- Amends: [Spec 2026-12-05 role package slimming](2026-12-05-role-package-slimming.md);
  [ADR 2026-12-05 role package soul and context injection](../adr/2026-12-05-role-package-soul-and-context-injection.md)
- Traces to: [SAD 05 building block view](../sad/05_building_block_view.md);
  [SAD data-and-state view](../sad/views/data-and-state.md)
- Tech refs: [scripts/osp_brief.py](../../scripts/osp_brief.py);
  [tests/test_osp_brief.py](../../tests/test_osp_brief.py)

## Background

K64 gave the AM a document-reads manifest (`.osp/context/reads/<role>.json`).
Worklog records already carry the stronger payload: structured entries with
`date`, `item`, `summary`, `files` (real repo-relative paths), `commit_hash`,
and `evidence` ([osp_events.py](../../scripts/osp_events.py#L127-L137)). A
separate document-list field is redundant — the records link the documents —
and the AM has no way to select which entries a worker sees beyond a fixed
last-five tail with 160-character summaries.

## Goals and non-goals

**Goals**

- One injection manifest with one semantic: select worklog records.
- Selected records render fuller than the default tail (evidence included),
  with explicit budgets and honest refusals.
- The AM's preference — worklog entries over documents — is a documented
  convention, visible in brief section order.

**Non-goals**

- No cross-role selection (a manifest reads its own role's worklog only).
- No existence validation on `files` paths (history, not live config).
- No machine enforcement of the worklog-over-documents preference.
- `--context` stays as the document-excerpt channel, unchanged.

## Decisions

| # | Decision |
|---|---|
| D1 | The manifest moves to `.osp/context/manifests/<role>.json` and its schema converges to `{"role": "<id>", "worklog": {"tail": <int>, "items": ["K<n>"], "match": "<summary substring>"}}`. The `reads` field is deleted; documents reach the worker via the primary document, `--context` excerpts, and `files` paths inside selected records. |
| D2 | The three selectors take effect in parallel (any hit selects the record). All absent, or manifest absent/empty, means no selection — today's behavior. A selection that matches zero records is REFUSED with the selector echoed. |
| D3 | A manifest with a `worklog` selection replaces the default last-five tail; without one the default tail is unchanged. |
| D4 | Selected records render fuller: `date + item + summary (≤400 chars) + commit_hash + evidence (clipped)`, ≤500 characters per record, section budget ≤4000 characters — over budget is REFUSED, never silently truncated. Entry count cap ≤20, over-cap REFUSED; duplicates de-duplicated. |
| D5 | Each selected record renders a `Files:` sub-list capped at 8 paths; beyond that an explicit `(+N more in .osp/roles/<role>/worklog.jsonl)` pointer. No existence validation; informational, not a must-read instruction. |
| D6 | Brief reading order puts the worklog section before document excerpts, making the preference visible. |
| D7 | The preference rule is a convention documented in `skills/osp-dispatch/SKILL.md` and `skills/osp-workflow/SKILL.md`: the AM prefers worklog entries when assembling context; documents only fill what the log cannot answer. |
| D8 | K64 artifacts are corrected in the same work item: Spec/ADR/SAD sentences that describe the `reads` field, plus the manifest path rename in SAD and skills text. |

## Acceptance criteria

- [x] AC1 `tests/test_osp_brief.py` covers: parallel selectors (tail/items/match), zero-match REFUSED with selector echo, replace-default-tail, per-record rendering with evidence, 8-path Files cap with explicit "+N more" pointer, ≤20-entry and ≤4000-character budgets REFUSED, role mismatch / invalid JSON / bad selector REFUSED, and manifest absent = unchanged behavior; the suite passes. (23 brief tests green; full suite 223 passed)
- [x] AC2 No `reads` reference remains in `scripts/`, `tests/test_osp_brief.py`, `skills/osp-dispatch/SKILL.md`, `skills/osp-workflow/SKILL.md`, or `docs/sad/`. (decision-log history rows and amendment banners intentionally keep the old path as record)
- [x] AC3 AC text and decisions D4/D5 of the K64 spec are amended; the K64 ADR and `docs/sad/09_architecture_decisions.md` record the amendment; SAD views 05, data-and-state, and 06 match the shipped manifest path and schema.
- [x] AC4 `skills/osp-dispatch/SKILL.md` and `skills/osp-workflow/SKILL.md` carry the worklog-first preference rule.
- [x] AC5 A dry run with a real manifest (e.g. `{"tail": 2}` on an active role) produces a brief whose selected records include evidence and a Files sub-list, replacing the default tail. (K51/engineer, 7467 chars, "### Worklog records (AM-selected)" present, evidence + capped Files rendered, default tail absent; also confirmed: a BOM-prefixed manifest is REFUSED)
