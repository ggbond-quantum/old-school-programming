---
name: osp-retrospective
description: '[Process & team] Review a completed Spec and its evidence; produce a sourced retrospective with actions and a verdict.'
---

# Retrospective (OSP)

Review a completed Spec and its evidence; produce a sourced retrospective with actions and a verdict.

## Trigger

- The active Spec has every `- [ ]` criterion checked, or the user asks to retro it; a milestone group of Specs is complete; or a session felt messy and process lessons matter.
- Not for work that is unfinished without explicit acceptance of an unfinished retro; not for a T-small task with no Spec (use the `osp-build` wrap-up); not while the cause of a failure is still unknown (fix the diagnosis first); and not to fix code immediately — this skill proposes, it does not implement.

## Procedure

A finished piece of work leaves a record: the Spec, the session checklist, commits, test output, and work logs. Read that record instead of memory, surface defects no single increment could show, and judge the work against the criteria it set for itself. Every finding carries a source: a file and line, a commit hash, a command output, or a work-log entry. A claim you cannot point at is not a finding.

1. **Fix scope and inventory evidence.** Name the Spec(s) under review; build an evidence table (item, source, present/missing). Missing evidence narrows the scope explicitly, so "checked and clean" is distinguishable from "never checked".

   | Input | Where | Required |
   |---|---|---|
   | Completed Spec | `docs/specs/<yyyy-mm-dd>-<slug>.md` | yes |
   | Session checklist | `.osp/plan.md` | yes |
   | Board rows | `.osp/kanban.md` | yes |
   | Commit history and diff | `git log`, `git diff` since the Spec date or first commit | yes |
   | Last test output | the command actually run, with its exit code | yes |
   | Decisions | `docs/adr/` | optional |
   | Prior lessons | retrospective sections in earlier Specs | optional |
   | Work logs | `.osp/roles/<id>/worklog.jsonl` (last records for reviewed roles) | optional |

2. **Apply the completion gate.** Count unchecked `- [ ]` lines in the Spec and `.osp/plan.md`. Ask whether to retro an unfinished Spec; if declined, stop and report. If accepted, record the open items in the summary; in an unattended run, list them under Assumptions and keep the machine verdict `rejected`.
3. **Reconcile criteria with reality.** Give every acceptance criterion one verdict — met, partial, not met, or unverifiable — plus proving evidence. Never infer a pass from a commit message or a green test alone.
4. **Review across boundaries.** Read the full diff and commits, weighting the seams between increments. Look for duplication, dead code, pattern divergence, scope creep, and Spec drift; report only what the diff shows. For code lenses, invoke `osp-code-review` on the Spec's diff and fold its verified findings in.
5. **Check behavior when runtime behavior changed.** Run the actual flow or command and record what you observed. Passing tests do not substitute for running the system; if it cannot be run, mark the finding unverifiable and say why.
6. **Review the process.** Reconstruct the sequence from `.osp/plan.md`, board moves, and commit timestamps: criteria checked before a done move, blocked duration, plan churn. Each process finding needs a trace.
7. **Offer a peer discussion (optional).** If asked for a multi-role discussion, seed it with sourced findings only; read the relevant packages from the OSP bundle (`roles/pm/`, `roles/architect/`, `roles/engineer/`).
8. **Decide.** Turn findings into action items with an owner, evidence, and target path; give each a disposition: fix now, new Spec, ADR, SAD view update, change TRD, or no action. State one verdict everywhere: `accepted`, `accepted-with-open-items`, or `rejected`. Any unchecked Spec criterion forces `rejected` unless a human override is recorded.
9. **Persist the lessons.** Append `## Retrospective <yyyy-mm-dd>` to the Spec with findings, sources, verdict, and action items. A durable decision gets an ADR via `osp-adr`; changed conventions/architecture update the affected SAD views and decision log; non-trivial technical requirements add a change TRD. Never rewrite a decided ADR; supersede it. Create no new dashboard or retrospective files.
10. **Close the session record.** Update the Write-back items in `.osp/plan.md` if live. Set the board row to `done` only when every Spec criterion is checked; never bypass the gate.
11. **Record the work log.** Write one decision record through the single writer, e.g. `python scripts/osp_events.py ask --item K<n> --role reviewer --authority within --question "retrospective verdict" --answer "<verdict>"` (machine fields are auto-filled; delivery records with a commit are derived by the commit gate, never typed). Never append JSON lines by hand to `.osp/roles/*/worklog.jsonl` — the hook refuses hand edits. If the write fails, report `work log not written: <reason>` and include the intended record.
12. **Report on one screen.** Spec path, evidence gaps, verdict and its rule, the findings table, persisted paths, and the work-log status.

**Decision points.** Unfinished criteria: stop, or proceed only with an explicit recorded override. Missing evidence: narrow the scope; never substitute inference for a source. Behavior not observable: mark unverifiable, do not claim a pass. Work-log write unavailable: report it as not written; never fabricate a file or hand-append JSON. A real decision becomes an ADR; a working habit stays in the Spec section.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Done and evidence: every finding cites a reachable source; one verdict is stated with its rule; the Spec carries the retrospective section; any ADR or TRD update is written; the board row is done through the gate, or the refusal is reported; the work log succeeded, or the failure and intended record are reported; no file was created outside the named paths.
- Quality checklist:
  - [ ] Evidence table complete, missing items named.
  - [ ] Every Spec criterion has a verdict and proof.
  - [ ] Cross-boundary and behavior checks actually ran.
  - [ ] Findings deduplicated and sourced.
  - [ ] Action items have owners and target paths.
  - [ ] Verdict matches the completion gate.
  - [ ] Lessons persisted in the Spec, ADR, or TRD.
  - [ ] Work-log outcome stated honestly.

## Stop

- No code changes during the retrospective; fixes become action items.
- No invented root causes, patterns, or sources.
- No new document types or dashboards; no bypassing the done gate or silently widening scope.
- No hour or day estimates presented as commitments.
- Never self-accept.
