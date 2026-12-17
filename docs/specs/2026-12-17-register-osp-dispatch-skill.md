---
id: spec-2026-12-17-register-osp-dispatch-skill
type: spec
work_item: null
status: draft
supersedes: null
owner: client
created: 2026-12-17
---

# Spec: Register osp-dispatch as a shared AM/PM skill

- Date: 2026-12-17
- Status: draft (client acceptance pending)
- traces_to: none (no PRD-level product change)
- Tech refs: SAD `docs/sad/05_building_block_view.md`, `09_architecture_decisions.md`, `12_glossary.md` (write-back rows); no change TRD — contract reorganization plus one read-only check script
- Related ADR: [ADR 2026-12-17 register osp-dispatch](../adr/2026-12-17-register-osp-dispatch-skill.md) (proposed; client acceptance is the first gate)
- Related ADR: [ADR 2026-12-17 retire prose-pinning tests](../adr/2026-12-17-retire-prose-pinning-tests.md) (test edits in this Spec follow that policy)

## Goal

Make dispatch a registered skill both leads load, with a two-part body
(placement self-check + dispatch execution) and a mechanical placement
checker; dissolve `skills/osp-workflow/dispatch.md` into its existing owners.

## Skill contract

`skills/osp-dispatch/SKILL.md`, standard entry format (Trigger / Procedure /
Gates / Stop), description starts `[Process & team]` and carries the trigger
words `dispatch`, `handoff`, `worktree`, `placement`.

- **Trigger:** the AM before the router->PM handoff; the PM before any
  specialist dispatch; any role receiving an Orca handoff before stage work.
  Not for triage grading (`osp-triage`), ticket attention (`osp-attention`),
  or the merge gate (`osp-pr`).
- **Procedure part 1 — Placement self-check:** worktree + branch = the bot's
  work area; correct repo and item branch (`feat|fix|refactor|exp|mvp/
  K<n>-<slug>`), never `main`; `Project dir:` ground truth; receipt path is
  the placement of record; missing worktree/branch -> ask the user
  (`orca worktree create`), never silent; wrong checkout -> switch or ask;
  record the outcome in the role worklog. Run
  `python scripts/osp_dispatch_check.py --item K<n>` first; failure blocks.
- **Procedure part 2 — Dispatch execution:** the current
  `dispatch.md` L187–324 verbatim in semantics: Hard rules; steps 1–6
  (osp_brief / orca handoff / worker-start / osp_events worker-start /
  monitor / osp_events worker-done); Parallel limits; Recovery. Orca 1.4.x
  pin and `orca orchestration --help` pre-validation stay.
- **Gates/Stop:** pointers to `protocol.md`, `delivery-git.md`,
  `osp-triage`, `osp-attention`; stop on `ROUTING_GAP`, failed placement
  check, or Orca unavailable (item stays `blocked`); never self-accept.

## Script contract: `scripts/osp_dispatch_check.py`

Read-only CLI, watchdog-style `_check(name, status, detail)` output, non-zero
exit when any check fails; no git writes, no file edits.

```
python scripts/osp_dispatch_check.py --item K<n> [--worktree <receipt-path>] [--json]
```

| Check | Pass condition |
|---|---|
| `project-dir` | `.osp/plan.md` records `Project dir: <absolute path>` and the path exists |
| `branch` | current branch matches the item branch (`feat|fix|refactor|exp|mvp/K<n>-<slug>`); `main`/master fails |
| `worktree` | cwd is a linked git worktree of the project repo (not the main checkout); with `--worktree`, the resolved path equals the receipt path |

## Destination map (dispatch.md dissolution)

| dispatch.md section (lines) | Destination |
|---|---|
| Orca adapter + Handoffs + Events/triggers prohibitions (6–27) | `protocol.md` (Orca-only rule, two handoff links, no-mode prohibitions) |
| Placement self-check (29–40) | skill Procedure part 1 (+ receipt rule from Hard rules) |
| Stage handoff (42–52) | `protocol.md` |
| Stage convergence and handoff budget (54–65) | `protocol.md` |
| Lead roles assignment table (67–78) | `protocol.md` |
| Router duties / Worker-lead duties prose (80–125) | delete — verify each rule already lives in `osp-triage`, `protocol.md`, `delivery-git.md`, `review.md`, `worklog.md`, or the role SOUL principles; any orphan rule moves to its owning skill, never back to shared prose |
| Worker order (127–151) | `protocol.md` (worker rules already in delivery-git/worklog/review; keep only the order + dispatcher assignment) |
| Presentation (153–166) | `osp-attention/SKILL.md` Procedure step 5 (replace the pointer with the rules) |
| Triggers, threads, channels (168–185) | `protocol.md` |
| Dispatch execution (187–324) | skill Procedure part 2 |
| Size history (326–337) | delete — `osp-triage/triage.md` owns re-grade boundaries |
| Child handoffs pointers (339–345) | delete — osp-tickets / osp-bug / osp-experiment own them |

`skills/osp-workflow/dispatch.md` is deleted; README file table and
ownership map updated (protocol.md row gains the migrated themes).

## Reference re-pointing (living files only)

`osp-triage/SKILL.md` L13, `osp-attention/SKILL.md` L52, `osp-tickets/SKILL.md`
L17, `osp-mvp/SKILL.md` L61, `feature-agile.md` L4, `bug-agile.md` L5,
tlarge-lane L5/L43, `delivery-git.md` L94, `doc-system.md` L97, `worklog.md`
L4, `osp-workflow/README.md` L16 + ownership map, `docs/CONTEXT.md` L26 —
re-point to `skills/osp-dispatch/SKILL.md` or the destination file per the
map. Grep `osp-workflow/dispatch.md` for the exact final list. Frozen
documents (accepted ADRs/Specs, worklogs) are never edited.

## Acceptance criteria

- [ ] The ADR is accepted by the client (status `accepted`) before any file
      move or test edit.
- [ ] `skills/osp-dispatch/SKILL.md` exists: `[Process & team]` description
      with the four trigger words, standard sections, Procedure with exactly
      the two parts; no third subject in the body.
- [ ] `scripts/osp_dispatch_check.py` implements the three checks, read-only,
      non-zero exit on failure; behavior tests cover pass, wrong branch,
      `main`, missing `Project dir:`, and receipt-path mismatch.
- [ ] `dispatch.md` deleted; every migrated section lives at its destination;
      duty-prose/size-history/child-pointer deletions verified against their
      owners (no rule loses its only owner).
- [ ] `roles/am/SOUL.md` and `roles/pm/SOUL.md` Skills tables list
      `osp-dispatch` with a Menu code.
- [ ] Surface tests expect 38 skills; osp-dispatch in `Process & team` and
      TRIGGERS, out of REMOVED; the triage-dispatch test points at the skill;
      dispatch-related tests assert structure and script behavior only
      (companion test-policy ADR).
- [ ] Living references re-pointed; frozen documents untouched; README table
      and ownership map updated.
- [ ] `docs/CONTEXT.md`, SAD 05/09/12, decision log, docs index updated.
- [ ] Full suite green; docs index and SAD checks pass.
- [ ] No gate, budget, or hard-rule semantics changed.

## Out of scope

- Any change to dispatch hard rules, handoff/attention budgets, client
  gates, or Orca command shapes.
- Re-registering `worklog` or other internal contracts.
- The repo-wide prose-pin cleanup beyond dispatch-related tests (owned by
  the companion test-policy Spec).

## Verification

- `tests/test_osp_skill_surface.py` (38 skills), the dispatch placement /
  session-branch / orca-adapter / super-agent tests in their post-policy
  form, and new `osp_dispatch_check` behavior tests pass.
- Full suite, docs index (`osp_docs_index.py check`), and SAD check pass.

## Write-back check

- [ ] ADR status flipped on client acceptance.
- [ ] SAD 05 file list, 09 decision log + ADR index, 12 glossary.
- [ ] `docs/CONTEXT.md` skill count and dispatch path.
- [ ] Refresh the digest: `python scripts/osp_init.py`.