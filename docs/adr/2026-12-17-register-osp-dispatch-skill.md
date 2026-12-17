---
id: adr-2026-12-17-register-osp-dispatch-skill
type: adr
work_item: null
status: accepted
supersedes: null
owner: client
created: 2026-12-17
---

# ADR: Register osp-dispatch as a shared AM/PM skill with a two-part body

- Date: 2026-12-17
- Status: accepted (client decision 2026-12-17: "两份都接受，开始实施")
- Reverses: [ADR 2026-12-11 skill-surface consolidation](2026-12-11-skill-surface-phase-consolidation.md) — the decision that merged osp-dispatch into `osp-triage`, for osp-dispatch only.
- Amends: [ADR 2026-12-16 osp-workflow theme reorganization](2026-12-16-osp-workflow-theme-reorganization.md) — decisions 1–2: `dispatch.md` loses its shared-contract status; its themes split per the destination map below.
- Fulfills: [ADR 2026-12-16 osp-tickets](2026-12-16-osp-tickets-decomposition-skill.md) — the follow-up "a separate ADR for the osp-dispatch / orca-adapter / protocol contract duplication" (its alternative "re-register osp-dispatch" was rejected then for lacking this ADR; this is that ADR).

## Context

`skills/osp-workflow/dispatch.md` is 345 lines mixing ten concerns: Orca
adapter rules, placement self-check, stage handoff, handoff budget, lead-role
assignment plus router/worker-lead duty prose, worker order, presentation,
triggers/channels, dispatch execution, size history, and child-handoff
pointers. Both leads (AM and PM) execute dispatch, but a path-only contract
has no skill trigger and is invisible in the host's skill registry — the same
gap K107 fixed for attention and watchdog. Several sections duplicate rules
already owned elsewhere (triage owns re-grade boundaries and `Project dir:`,
delivery-git owns worker commit prohibitions, worklog owns record discipline,
review owns the reviewer scope). The placement self-check has no mechanical
support: `osp_watchdog.py check_mainline` only checks cleanliness and
`osp_brief.py --placement` is an unchecked string.

Client decision (2026-12-17): promote dispatch to a registered skill shared
by AM and PM; the skill body keeps exactly two parts — the pre-dispatch
self-check of the bot's work area (worktree and branch, with a CLI check
script) and the Dispatch execution section. Everything else migrates to its
existing owner or is deleted as duplication.

## Decision

1. **Register `skills/osp-dispatch/SKILL.md`** under `Process & team`, loaded
   by both `roles/am` and `roles/pm` (Skills table rows). The Procedure has
   exactly two parts:
   - **Placement self-check (before any dispatch or stage work):** the
     workspace/worktree and branch are the bot's work area — correct repo,
     item branch (`feat|fix|refactor|exp|mvp/K<n>-<slug>`), never `main`;
     `Project dir:` in `.osp/plan.md` is the ground truth; the
     `orca worktree create` receipt path is the placement of record; missing
     placement is asked, never created silently; outcome recorded in the
     role worklog. Run `python scripts/osp_dispatch_check.py --item K<n>`
     first; a failed check blocks the dispatch.
   - **Dispatch execution:** the full current section (Hard rules; the six
     steps brief / handoff / worker-start / write-back / monitor /
     worker-done; Parallel limits; Recovery), semantics unchanged, command
     shapes still pinned to Orca 1.4.x.
2. **Add `scripts/osp_dispatch_check.py`** (watchdog-style checks, non-zero
   exit on failure): `project-dir` (recorded and exists), `branch` (item
   branch, never `main`), `worktree` (a linked worktree of the item repo;
   when a receipt path is supplied, it must match). Read-only; no git writes.
3. **Delete `dispatch.md`; migrate the remaining themes:**
   - `protocol.md` receives: Orca-only adapter rule and the two handoff
     links, lead-role assignment table, stage handoff, handoff budget,
     worker order, triggers/threads/channels.
   - `osp-attention/SKILL.md` receives the Presentation rules (channels,
     proxy rounds, verbatim presentation).
   - Deleted as duplication (owner verified before deletion): router and
     worker-lead duty prose (triage, protocol, delivery-git, review, worklog
     and the role SOUL principles already own every rule), size history
     (`osp-triage/triage.md` owns re-grade boundaries), child-handoff
     pointers (osp-tickets / osp-bug / osp-experiment own them).
4. **Surface 37 → 38.** Update the surface tests (osp-dispatch leaves
   REMOVED, joins `Process & team`, gains trigger words), re-point the ~12
   living references, and write back SAD 05/09/12 and `docs/CONTEXT.md`.
   Test edits follow the companion test-policy ADR (structure and script
   behavior, not prose pins).
5. **Behavior-preserving:** no gate, budget, hard rule, or ownership
   semantics change; every rule keeps exactly one owner.

## Plain-language summary (mandatory, ≤ 150 words)

The rules for handing work between bots live in a 345-line shared file that
no bot can invoke directly, and much of it repeats rules other files already
own. This decision turns the two parts a dispatcher actually needs into one
small registered skill both the AM and the PM load: first, check your work
area — the right repository, the item's own branch and worktree, never the
mainline — with a new command-line checker; second, the exact dispatch steps
(build the brief, hand off, start the worker, record it, monitor, record the
result). The remaining subjects move to the files that already own them:
the stage pipeline file takes handoff and trigger rules, the attention skill
takes presentation rules, and pure duplication is deleted. Nothing about
gates, budgets, or hard rules changes; dispatching becomes visible,
invokeable, and mechanically checked.

## Alternatives considered

- Keep dispatch as a path-only contract — rejected: no visible trigger for
  a duty both leads run constantly; the K107 precedent applies.
- Register the whole 345-line file as the skill body — rejected (client):
  most sections are duplication or belong to other owners; a dispatcher
  needs the self-check and the execution steps, not ten subjects.
- Move router/worker-lead duty prose into `roles/` packages — rejected:
  role packages are persona-only by the README ownership rule; procedures
  live in skills, and every duty rule already has a skill owner.

## Consequences

- Positive: dispatch gains a trigger and a mechanical placement check;
  dispatch.md's ten-subject load splits; duplication removed; one owner per
  rule restored for the affected sections.
- Negative / costs: one more description on the surface; ~12 living
  references re-pointed; protocol.md grows by the migrated sections;
  surface and dispatch tests updated; one ADR + Spec cycle before edits.
- Follow-ups: implement per
  `docs/specs/2026-12-17-register-osp-dispatch-skill.md` after client
  acceptance; write back SAD 05/09/12, the decision log, and the docs index.