---
id: adr-2026-12-17-slice-terminology
type: adr
work_item: null
status: accepted
supersedes: null
owner: client
created: 2026-12-17
---

# ADR: Rename parent/child Spec terminology to item Spec / slice Spec

- Date: 2026-12-17
- Status: accepted (client decision 2026-12-17: "确认 ADR 并执行 M1–M6 实施"; includes the `item_branch` extension)
- Amends terminology only: [ADR 2026-12-16 unified slice dispatch](2026-12-16-unified-slice-dispatch.md) and [ADR 2026-12-16 osp-tickets](2026-12-16-osp-tickets-decomposition-skill.md). Every mechanism decision in both ADRs stands unchanged.

## Context

The 2026-12-16 ADRs already established that a child Spec is an independent
vertical slice of its parent work item: no own K, branch, or worktree. The
parent/child naming survived in roughly twenty live skill files and suggests a
work-item hierarchy that no longer exists. Two distinct meanings of "parent
Spec" add to the confusion:

- Slice contexts (T-medium, MVP): the item's main Spec, paired with child Spec
  skeletons that are really slices.
- T-large / refactor lanes: simply the item's main Spec (Refactor brief,
  baseline, review and acceptance sections); these lanes explicitly have no
  child Specs and no child Ks, so the "parent" prefix is a relic.

Real parent/child work items still exist and are a different concept:
Experiment `iterate` children (`protocol_source`), Bug diagnostic children,
and the kanban `parent` column enforced by `scripts/osp_board.py`.

## Decision

1. **Terminology mapping (prose, live files only):**

   | Old | New |
   |---|---|
   | child Spec (slice skeleton) | slice Spec |
   | parent Spec (any context) | item Spec, or "the Spec" |
   | `## Child delivery` | `## Slice delivery` |
   | `## Child index` | `## Slice index` |
   | parent-branch mode | item-branch mode |
   | MVP foundation child / children | foundation slice / slices |

   "behavior ticket" and "slice" stay as they are. Branch names
   (`feat/K<n>-<slug>` etc.) and all dispatch/verification/merge mechanics are
   unchanged.

2. **Front-matter keys:** slice skeletons replace `parent: K<n>` with
   `slice_of: K<n>` and `parent_branch` with `item_branch`. `work_item` stays
   the item's K; `size`, `covers`, `verify`, `blocked_by` are unchanged. The
   Spec template comment becomes "Optional slice keys". The four live K74
   draft skeletons (2026-12-07) migrate to the new keys.

3. **Real hierarchy keeps parent/child:** Experiment children, Bug diagnostic
   children, the kanban `parent` column, `osp_board.py` (schema, `--parent`,
   done gate), and `protocol_source` are untouched.

4. **History is not rewritten:** pre-2026-12-17 ADRs and specs keep their
   wording; this ADR records the terminology change. In frozen documents,
   `parent:` on a slice skeleton means `slice_of:`.

5. **Test policy:** per [ADR 2026-12-17 retire prose-pinning tests](2026-12-17-retire-prose-pinning-tests.md),
   update structural checks (section headings, field tokens) to the new
   names; create no new prose pins; retire or update the surviving
   "Parent and child Specs" token check in `tests/test_osp_mvp_route.py`.

## Plain-language summary (mandatory, ≤ 150 words)

A slice is a vertical piece cut from one task K<n>; it is not a child task.
The old words "parent Spec" and "child Spec" made it sound like a family of
separate work items, which the 2026-12-16 rules already abolished. We rename
the words to match the rules: the task's main document is the item Spec, each
cut is a slice Spec, and the shared-branch rule is item-branch mode. The
machine key `parent:` on a slice becomes `slice_of:` so nothing can mistake a
slice for a child work item. Real parent/child items (experiment iterations,
bug diagnosis, the kanban parent column) keep their names. No rule, branch,
gate, or script changes; only words, one template, four draft skeletons, and
the structural test tokens move.

## Alternatives considered

- Keep parent/child naming — rejected: it implies a work-item hierarchy the
  2026-12-16 ADRs removed; the client ruled the wording outdated.
- Prose-only rename, keep the `parent:` key — rejected by client decision
  (2026-12-17): `slice_of:` makes the slice-of relation unambiguous at the
  machine level; migration cost is four draft files.
- Rewrite historical ADRs/specs — rejected: they are immutable records; a
  terminology ADR plus a glossary note is the durable fix.

## Consequences

- Positive: one vocabulary across skills, templates, and the glossary; a
  slice can no longer be confused with a child work item; T-large "parent
  Spec" relic wording disappears.
- Negative / costs: prose edits across ~20 live files plus SAD/README
  writeback; four draft skeletons migrate keys; structural test tokens update
  in the same commits as the prose they check.
- Follow-ups: implementation per `docs/specs/2026-12-17-slice-terminology.md`
  after client acceptance; glossary notes the former names.
