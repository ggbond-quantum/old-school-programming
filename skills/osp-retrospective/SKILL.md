---
name: osp-retrospective
description: '[Process & team] Review a completed Spec and its evidence; produce a sourced retrospective with actions and a verdict.'
---

# Retrospective

## Trigger

- Every `- [ ]` criterion of the active Spec is checked, the user asks to retro
  it, a milestone group is complete, or a messy session needs process lessons.
- Not for unfinished work without explicit acceptance, a T-small task with no
  Spec (`osp-build` wrap-up), or an open diagnosis. Proposes, never implements.

## Procedure

Read the record (Spec, checklist, commits, test output, work logs), not memory.
Every finding carries a source — file and line, commit hash, command output, or
work-log entry; a claim you cannot point at is not a finding.

1. **Fix scope and inventory evidence.** Name the Spec(s); build an evidence
   table (item, source, present/missing). Required: the Spec
   (`docs/specs/<yyyy-mm-dd>-<slug>.md`), `.osp/plan.md`, `.osp/kanban.md`,
   `git log`/`git diff`, the last test command + exit code. Optional:
   `docs/adr/`, earlier retrospectives, worklogs. Missing evidence narrows the
   scope: "checked and clean" differs from "never checked".
2. **Completion gate.** Count unchecked `- [ ]` lines in the Spec and
   `.osp/plan.md`. Ask whether to retro an unfinished Spec; if declined, stop.
   If accepted, record the open items; unattended, list them under Assumptions
   and keep the verdict `rejected`.
3. **Reconcile criteria.** One verdict per criterion — met, partial, not met,
   or unverifiable — plus proving evidence; never infer a pass from a commit
   message or a green test.
4. **Review across boundaries.** Read the full diff, weighting seams between
   increments: duplication, dead code, pattern divergence, scope creep, Spec
   drift. Report only what the diff shows; fold in verified `osp-code-review`
   findings.
5. **Check behavior.** When runtime behavior changed, run the actual flow and
   record observations; passing tests do not substitute. Cannot run: mark the
   finding unverifiable and say why.
6. **Review the process.** Reconstruct the sequence from `.osp/plan.md`, board
   moves, and commit timestamps: criteria checked before a done move, blocked
   duration, plan churn. Each process finding needs a trace.
7. **Peer discussion (optional).** Seed with sourced findings only; read the
   relevant packages (`roles/pm/`, `roles/architect/`, `roles/engineer/`).
8. **Decide.** Action items carry an owner, evidence, target path, and a
   disposition: fix now, new Spec, ADR, SAD view update, change TRD, or no
   action. One verdict: `accepted`, `accepted-with-open-items`, or `rejected`;
   an unchecked Spec criterion forces `rejected` unless a human override is
   recorded.
9. **Persist the lessons.** Append `## Retrospective <yyyy-mm-dd>` to the Spec:
   findings, sources, verdict, action items. Durable decisions get an ADR via
   `osp-adr` (supersede, never rewrite); changed conventions or architecture
   update the SAD views and decision log; non-trivial technical requirements
   add a change TRD. No new dashboards or files.
10. **Close the session record.** Update live Write-back items in
    `.osp/plan.md`; set the board row to `done` only when every Spec criterion
    is checked.
11. **Record the work log.** One decision record through the single writer,
    e.g. `python scripts/osp_events.py ask --item K<n> --role reviewer
    --authority within --question "retrospective verdict" --answer "<verdict>"`.
    Never hand-append worklog JSON — the hook refuses hand edits. On failure
    report `work log not written: <reason>`.
12. **Report on one screen.** Spec path, evidence gaps, verdict and its rule,
    findings table, persisted paths, work-log status.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Every finding cites a reachable source; every criterion has a verdict and
  proof; lessons persisted; the done gate and work-log outcome are reported.

## Stop

- No code changes; fixes become action items. No invented causes or sources.
- No new document types; no bypassing the done gate or silently widening scope.
- Never self-accept.