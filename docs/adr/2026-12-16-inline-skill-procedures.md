---
id: adr-2026-12-16-inline-skill-procedures
type: adr
work_item: null
status: accepted
supersedes: null
owner: client
created: 2026-12-16
---

# ADR: Inline skill procedures into SKILL.md (supersedes decision 2 of ADR 2026-12-11)

- Date: 2026-12-16
- Status: accepted (client decision 2026-12-16: "进行批量阶段，然后参考文件的文件名不需要使用 osp- 开头")
- Supersedes: decision 2 ("Thin entry, deep references") of [ADR 2026-12-11 skill surface phase consolidation](2026-12-11-skill-surface-phase-consolidation.md) — decisions 1, 3, 4, and 5 stand.

## Context

- The 2026-12-11 decision split each owner into a thin `SKILL.md` plus a body at
  `references/osp-<mode>.md`. In practice this only slimmed the entry file: the
  `SKILL.md` kept a mode table and pointers, while the flow a session must
  follow lived one file away.
- Every reference file also carried an `osp-` filename prefix inside a skill
  directory whose name already identifies the owner.
- Evidence: `git diff` of the 34 rewritten `SKILL.md` entries; `tests/test_osp_skill_budget.py`, `tests/test_osp_skill_surface.py`, `tests/test_osp_architecture_lane.py`.

## Decision

1. **Each `SKILL.md` owns its necessary procedure inline.** The entry has the
   sections Trigger, Procedure, optional Recipes, Gates, Stop; the former
   `references/osp-<owner>.md` body is merged back into Procedure/Gates/Stop
   and the owner-body file is deleted.
2. **`## Modes` becomes `## Recipes`.** Only genuine method or route documents
   stay as on-demand references, listed as `Recipe | Read when` rows; a skill
   with no variants omits the section.
3. **Reference filenames drop the `osp-` prefix** in every skill directory and
   in `skills/osp-workflow/` (`worklog.md`, `merge.md`, `sprint-planning.md`,
   `baseline.md`, and so on). The filename states the topic, not the owner.
4. **Optional code-intelligence skill `serena` is untouched**, and historical
   records (accepted ADRs, specs, plans, TRDs, handoffs) are not rewritten.

## Plain-language summary (mandatory, ≤ 150 words)

The previous cleanup made each skill's main file short by moving its actual
instructions into a separate reference file. That saved lines but did not make
the skill simpler: an agent still had to open a second file to know what to do,
and every reference file repeated the `osp-` prefix. This decision puts each
skill's real procedure back into its own `SKILL.md`, removes filler and
duplicated purpose text, and keeps only optional method or route documents as
on-demand recipes. Reference filenames no longer start with `osp-`. The cost is
a one-time edit of 34 entries, their pointers, and their tests; the benefit is
one file to read per skill, with every necessary step and gate in it.

## Alternatives considered

- Keep the thin entry and only drop the `osp-` prefix — rejected: the fake
  slimming remains and the procedure is still one hop away.
- Inline everything and delete all references — rejected: method and route
  documents serve several entry points and are genuine choices.
- Rewrite historical ADRs, specs, and plans to the new paths — rejected:
  accepted records stay frozen; only active surface text follows this change.

## Consequences

- Positive: each registered OSP skill is actionable from one `SKILL.md`;
  active path mentions and recipe tables use unprefixed filenames.
- Negative / costs: all active pointers and pinned tests move in one batch;
  `## Recipes` replaces the old `## Modes` vocabulary.
- Follow-ups: keep the skill budgets in `tests/test_osp_skill_budget.py`;
  update docs overview, SAD 05/09/12, and the docs index.
