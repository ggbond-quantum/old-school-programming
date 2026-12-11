---
id: adr-2026-12-11-demote-osp-workflow-to-contract-directory
type: adr
work_item: null
status: accepted
supersedes: null
owner: client
created: 2026-12-11
---

# ADR: Demote osp-workflow to the shared-contract directory (amends ADR 2026-12-07)

- Date: 2026-12-11
- Status: accepted (client decision)
- Amends: [ADR 2026-12-07 skill surface and external tool boundary](2026-12-07-skill-surface-and-external-tool-boundary.md) — decision 1 ("keep every skill") and decision 7 ("keep every host-install path") are narrowed for this one directory; every other decision in that ADR stands.

## Context

A duplication audit of `skills/osp-workflow/` (SKILL.md + protocol.md +
teaching.md + roundtable.md, about 55 KB) against the other skills found the
same rule stated in up to four places: the capability-routing paragraph
(core stage 6 vs `osp-triage` step 6), the merge-queue refresh rule (protocol vs
`osp-merge` vs `osp-dispatch` vs `osp-implement-spec`), the Bug/Experiment
child handoffs (protocol vs the two type skills vs `osp-triage`), the extension
contract (protocol vs `osp-extension`), the stage-PR contract (protocol vs
`osp-pr`), the worklog schema list (protocol vs `osp-worklog`), and the
experiment freeze rules (protocol vs `osp-experiment` vs the validation route).

`osp-workflow` was already a pseudo-skill: its own description says "Do not
invoke this skill directly", `osp-help` tells users it "is not a separate
choice", yet the root README and the `old-school-programming` skill still
advertised `/osp-workflow` as a user entry point. The seven type workflows load
its contracts by reading `protocol.md` by path; the `SKILL.md` front-matter
plays no role in that loading.

## Decision

1. **Demote, not delete.** `skills/osp-workflow/` stops being a registered
   skill: `SKILL.md` is removed and the directory becomes the shared-contract
   document directory with a `README.md` index. `protocol.md`, `teaching.md`,
   and `roundtable.md` keep their paths, so every existing
   `../osp-workflow/*.md` reference stays valid.
2. **protocol.md stays canonical.** The type contracts the tests pin to it
   stay: the four Document tiers, the four Review matrices, the Bug/Experiment
   child handoffs, Experiment freeze and evidence, P0 containment, the merge
   queue, the T-large architecture and Refactor lane gates, the lead roles,
   placement self-check, stage handoff, and the triggers/threads/channels
   contract.
3. **One owner per duplicated rule.** Where another skill already owns the
   full contract, protocol.md keeps only the pinned summary and points to the
   owner: stage PR -> `osp-pr`; merge-gate detail -> `osp-merge`; worklog
   schema -> `osp-worklog`; extension contract -> `osp-extension`; capability
   routing detail -> `osp-triage` step 6; review lenses and depths ->
   `osp-code-review`. The SKILL.md overview content (lead-role summary, the
   shared stage pipeline) is folded into protocol.md so nothing is lost.
4. **Tests follow the content.** The tests that asserted against
   `skills/osp-workflow/SKILL.md` now assert against `protocol.md`; the
   packaging test checks the directory ships `protocol.md` instead of a
   `SKILL.md`.
5. **Entry-point wording is fixed.** The README flow, the generated
   AGENTS prompt, `osp-help`, and `old-school-programming` no longer present
   `/osp-workflow` as a user command; intake is `/osp-triage`.

## Plain-language summary (mandatory, ≤ 150 words)

The osp-workflow folder stops pretending to be a skill. Nobody could start it
directly anyway; the seven real workflows just read its files. So we delete its
SKILL.md, keep protocol.md, teaching.md, and roundtable.md exactly where they
are, and add a README that says who owns which rule. Each duplicated rule now
has one home: the merge gate lives in osp-merge, the stage PR in osp-pr, the
worklog schema in osp-worklog, the extension registry in osp-extension, and
protocol.md keeps the contracts the tests pin to it. Nothing is lost: the
stage pipeline that SKILL.md described now lives in protocol.md. Tests are
updated to read protocol.md instead of SKILL.md, and the README no longer
shows /osp-workflow as a command — you start work with /osp-triage.

## Alternatives considered

- Delete the directory outright — rejected: protocol.md is the only home for
  many pinned contracts and the tests read it by path.
- Keep SKILL.md and only slim wording — rejected: the directory is not a
  skill by function; keeping the registration keeps the dead menu entry and
  the README contradiction.
- Merge osp-workflow into osp-triage — rejected: triage owns intake, not the
  gates; the 2026-12-07 ADR rejected skill merging and that reasoning still
  holds for the seven real workflows.

## Consequences

- Positive: one authoritative home per rule; the skill list loses a
  non-invocable entry; the README entry-point contradiction is gone; the
  directory gains a written ownership index.
- Negative / costs: every host that scans `skills/*/SKILL.md` sees one fewer
  skill; future dedup work (K86 Stage A) must reference the new README index
  instead of the old SKILL.md description.
- Follow-ups: K86 Stage A wording dedup continues per the 2026-12-07 plan;
  update SAD 05/09 rows and rebuild the docs index.
