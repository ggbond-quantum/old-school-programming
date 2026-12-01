---
name: osp-retrospective
description: 'Review a completed Spec and the evidence it left behind — checked criteria, commits, test output, and work logs — and produce a sourced retrospective with action items and an acceptance verdict. Use when the user says "run a retrospective" or "retro the finished Spec".'
---

# Retrospective (OSP)

A finished piece of work leaves a record: the Spec, the session checklist, commits, test output, and work logs. Read that record instead of memory, surface defects no single increment could show, and judge the work against the criteria it set for itself.

Every finding carries a source: a file and line, a commit hash, a command output, or a work-log entry. A claim you cannot point at is not a finding — drop it.

## When to use

- The active Spec has every `- [ ]` criterion checked, or the user asks to retro it.
- A milestone group of Specs is complete.
- A session felt messy and process lessons matter.

## When not to use

- Work is unfinished and the user has not explicitly accepted an unfinished retro.
- The task is T-small with no Spec: use the old-school-programming wrap-up and add an ADR only if a real decision was made.
- The cause of a failure is still unknown: fix the diagnosis first.
- You intend to fix code immediately: this skill proposes, it does not implement.

## Inputs

| Input | Where | Required |
|---|---|---|
| Completed Spec | `docs/specs/<yyyy-mm-dd>-<slug>.md` | yes |
| Session checklist | `.osp/plan.md` | yes |
| Board rows | `.osp/kanban.md` | yes |
| Commit history and diff | `git log`, `git diff` since the Spec date or first commit | yes |
| Last test output | the command actually run, with its exit code | yes |
| Decisions | `docs/adr/` | optional |
| Prior lessons | retrospective sections in earlier Specs | optional |
| Work logs | `GET http://127.0.0.1:6677/api/worklogs?project=<id>&role_id=<id>` when the server runs | optional |

## Procedure

1. **Fix scope and inventory evidence.** Name the Spec or Specs under review. Build an evidence table: item, source, present or missing. When evidence is missing, narrow the scope explicitly and say so, so a reader can tell "checked and clean" from "never checked".
2. **Apply the completion gate.** Count unchecked `- [ ]` lines in the Spec and `.osp/plan.md`. If any remain, ask whether to retro an unfinished Spec. If the user declines, stop and report; do not proceed. If they accept, record the accepted-open items in the summary. In an unattended run, proceed and list the items under Assumptions; the machine verdict stays rejected.
3. **Reconcile criteria with reality.** Give every declared acceptance criterion one verdict — met, partial, not met, or unverifiable — plus the evidence that proves it. Never infer a pass from a commit message or a green test alone.
4. **Review across boundaries.** Read the full diff and the commits, weighting the seams between increments, where no single session saw both sides. Look for duplication, dead code, pattern divergence, scope creep, and Spec drift. Report only what the diff shows. For the code lenses, invoke the `osp-code-review` skill on the Spec's diff and fold its verified findings in; do not reimplement review. If that skill is unavailable, run the same lenses inline and record the narrowing.
5. **Check behavior when runtime behavior changed.** Run the actual flow or command and record what you observed. Passing tests do not substitute for running the system. If it cannot be run, mark the finding unverifiable and say why.
6. **Review the process.** Reconstruct the sequence from `.osp/plan.md`, board moves, and commit timestamps: were criteria checked before a done move, what was blocked and for how long, did the plan churn? Each process finding needs a trace, not an impression.
7. **Offer a peer discussion (optional).** If the user asks for a multi-role discussion, seed it with the sourced findings only. Load the relevant packages — `osp load pm --json`, `osp load architect --json`, `osp load engineer --json` — and let each speak to evidence. Unsourced opinions are not findings.
8. **Decide.** Turn findings into action items with an owner, evidence, and target path. Give each finding a disposition: fix now, new Spec, ADR, TRD update, or no action. State one verdict, spelled one way everywhere: `accepted`, `accepted-with-open-items`, or `rejected`. Any unchecked Spec criterion forces `rejected` unless a human override is recorded.
9. **Persist the lessons.** Append a dated `## Retrospective <yyyy-mm-dd>` section to the Spec with findings, sources, verdict, and action items. If a durable decision or changed standard came out of it, scaffold an ADR with `/osp-doc adr` and fill Context / Decision / Alternatives / Consequences. If conventions or architecture changed, update `docs/trd/.../conventions.md` or `architecture.md`. Never rewrite a decided ADR; supersede it. Create no new dashboard or retrospective files.
10. **Close the session record.** Update the Write-back items in `.osp/plan.md` if the session is still live. Move the board row only through the tool: `osp board-move <id> done` — if it refuses, the listed criteria are genuinely unchecked; finish them or amend the Spec, never hand-edit the board.
11. **Append a work log.** With the server running, send the review role's entry:
    `POST http://127.0.0.1:6677/api/worklogs?project=<id>` with `{"role_id":"reviewer","summary":"<one line>","files":["<changed paths>"],"commit_hash":"<short hash or null>","session":"<active Spec path or task:<slug>>"}`.
    If the server is not running or the call fails, report `work log not written: <reason>` and include the intended JSON in the report.
12. **Report on one screen.** Spec path, evidence gaps, verdict and the rule that produced it, the findings table, persisted paths, and the work-log status.

## Decision points

- Unfinished criteria: stop, or proceed only with an explicit recorded override.
- Missing evidence: narrow the scope; never substitute inference for a source.
- Behavior not observable: mark unverifiable, do not claim a pass.
- Server unavailable: report the work log as not written; do not fabricate a ledger file.
- Lesson is a real decision: ADR; lesson is only a working habit: keep it in the Spec section.

## Done when

- Every finding cites a reachable source.
- One verdict is stated, and the rule behind it is visible.
- The Spec carries the retrospective section; any ADR or TRD update is written.
- The board row is done through the gate, or the refusal is reported.
- The work log succeeded, or the failure and intended JSON are reported.
- No file was created outside the paths named above.

## Quality checklist

- [ ] Evidence table complete, with missing items named
- [ ] Every Spec criterion has a verdict and proof
- [ ] Cross-boundary and behavior checks actually ran
- [ ] Findings deduplicated and sourced
- [ ] Action items have owners and target paths
- [ ] Verdict matches the completion gate
- [ ] Lessons persisted in the Spec, ADR, or TRD
- [ ] Work-log outcome stated honestly

## Boundaries

- No code changes during the retrospective; fixes become action items.
- No invented root causes, patterns, or sources.
- No new document types or dashboards.
- No workaround of the done gate and no silent scope widening.
- No hour or day estimates presented as commitments.
