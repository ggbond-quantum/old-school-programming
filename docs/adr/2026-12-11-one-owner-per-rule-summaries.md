---
id: adr-2026-12-11-one-owner-per-rule-summaries
type: adr
work_item: null
status: accepted
supersedes: null
owner: client
created: 2026-12-11
---

# ADR: One owner per rule — the owner holds the text, protocol.md holds a summary

- Date: 2026-12-11
- Status: accepted (client decision)
- Amends: [ADR 2026-12-11 demote osp-workflow to the shared-contract directory](2026-12-11-demote-osp-workflow-to-contract-directory.md) — decision 2 ("protocol.md stays canonical") is narrowed for the eight rules below; decisions 1, 3, 4, and 5 stand.

## Context

The demotion ADR removed `skills/osp-workflow/SKILL.md` and added a README
ownership index. It also kept "the merge queue", the Bug/Experiment child
handoffs, and the Experiment freeze rules canonical in `protocol.md`, while its
decision 3 assigned the stage PR, the merge gate, the worklog schema, the
extension contract, capability routing, and the review depths to owner skills.
Both copies stayed in full, so the same rule had two complete texts and two
conflicting owner claims.

A review of commits `1c89835..e95ec38` confirmed eight duplicated sections:
`protocol.md:44-50` repeated `osp-triage` step 6; `protocol.md:201-213`
repeated `osp-code-review`'s quick/thorough table; `protocol.md:291-300`
restated the worklog write discipline owned by `osp-worklog`;
`protocol.md:317-328` repeated `osp-pr`'s granularity and first pass;
`protocol.md:379-395` repeated `osp-merge`'s queue rules; `protocol.md:448-455`
and `471-477` repeated the Bug/Experiment child contracts; and
`protocol.md:609-618` repeated `osp-extension`'s activation and stage table.
Tests pinned the duplicates in place (`tests/test_osp_extension.py:146-163`),
and the README index disagreed with the ADR's canonical list.

## Decision

1. The owner skill holds the full rule; `protocol.md` holds one summary
   sentence and the owner path. Cross-route sequencing and principles that no
   single skill can own stay in `protocol.md`.
2. The eight rules move to their owners: capability routing → `osp-triage`
   step 6; review depth and lenses → `osp-code-review`; worklog write
   discipline → `osp-worklog`; stage PR → `osp-pr`; merge-queue detail →
   `osp-merge`; Bug child handoffs → `osp-bug` plus `routes/bug-agile.md`;
   Experiment freeze and evidence → `osp-experiment` plus its routes;
   extension schema and stage application → `osp-extension`.
3. `protocol.md` remains canonical for the shared stage pipeline, document
   tiers, per-type review matrices, severity, the commit request/flow/messages,
   the branch model, lead roles, client interaction modes, triggers/threads/
   channels, the placement self-check, stage handoff and budget, the done gate,
   P0 containment, and the lane gates.
4. A test pins a token to the file that owns it; `protocol.md` is asserted only
   for the pointer path and the cross-route sentence.

## Plain-language summary (mandatory, ≤ 150 words)

Every rule now has exactly one home. Before this decision, `protocol.md` and a
skill such as `osp-merge` each carried the full rule, so a reader could not
tell which one to trust, and a later cleanup could delete the only good copy.
Now the skill that does the job owns the text, and `protocol.md` keeps one
sentence plus the path to it. Nothing new is enforced; this is a location
change. The cost is one extra hop when you need the full merge, PR, or
extension detail. The benefit is that changing a rule means editing one file,
and the README ownership index finally describes the repository as it is.

## Alternatives considered

- Keep `protocol.md` canonical and delete the owner copies — why not: the owner
  skills would have to open `protocol.md` to do their own job, and the owner
  tests would lose their subject.
- Keep both copies and sync them by script — why not: no generator exists, and
  drift returns the first time one side is edited.
- Leave only a bare pointer without a summary — why not: a reader could not tell
  which phase reads which contract without opening every skill.

## Consequences

- Positive: one full text per rule; `protocol.md` becomes a routing map; K86
  Stage A has a defensible index.
- Negative / costs: two hops to reach merge/PR/extension detail; a summary can
  lag if an owner changes without touching it, because tests assert the pointer
  and the owner tokens, not semantic equality.
- Follow-ups: continue K86 Stage A against the README index; if a rule becomes
  cross-route later, move it back by a new ADR, never by re-copying.
