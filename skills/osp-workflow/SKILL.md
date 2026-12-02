---
name: osp-workflow
description: 'The Account Manager playbook for the five work types in single-host L0: intake → framing → specify → execute (TDD) → review → merge → accept → writeback. Uses the AM role, role packages, files, hooks, inbox, and board; no server or terminal CLI. Use when starting any structured task.'
---

# OSP Workflow — the AM Playbook

Perform the following **in English**:

> **Rule:** OSP governs process, not domain knowledge. Domain work belongs to the
> domain skill/plugin/MCP; OSP records the handoff and the evidence.

0. **Load the AM role** — read `roles/am/role.toml` and
   `roles/am/SKILL.md`. The AM is the client's only account entry. Do not
   start work before it is loaded.

0a. **Watchdog** — run `/osp-watchdog` before dispatch and at each checkpoint.
    `normal` continues; `degraded` starts no new dispatch; `frozen` stops for a
    human ticket. The weekly review uses `scripts/osp_metrics.py weekly`.

1. **Intake** — run `/osp-triage`: type, family, size, decision class, attention
   budget, links, capabilities. Create `K<n>` and move it to `doing`. The five
   types are feature / bug / experiment / architecture / algorithm.

1a. **Route selection** — for a Feature, read `triage.md` for the five-signal
    size: T-small / T-medium -> `routes/feature-agile.md`; T-large ->
    `routes/feature-architecture.md`. The route's stage table defines the order;
    `protocol.md` carries the shared gates. For an algorithm or experiment, read
    `skills/osp-algorithm/SKILL.md`: the Algorithm Note is the primary document,
    and experiments are child rows created with `--parent K<n>`. Other types use
    the generic sequence below until their route file lands.

2. **Framing** — route to the specialist: `r-analyst` for feature/bug/experiment,
   `architect` for architecture, `algo-designer` for algorithm. The client
   confirms the problem, boundaries, and acceptance criteria at the framing gate.
   Never skip it; record the confirmed framing in the primary document. For a
   Feature, the route's problem-definition stage owns this gate:
   `osp-problem-definition` and `osp-grill` replace a separate framing step.

3. **Specify** — the specialist writes the primary document:
   - Spec for feature / bug / experiment (the Experiment Spec is
     `templates/experiment-spec.md` and its row carries `parent`);
   - ADR + TRD for architecture;
   - Algorithm Note for algorithm (`templates/algorithm-note.md`; experiments
     are child rows, not stages inside the note).
   Specs use checkable `- [ ]` criteria; an ADR or Algorithm Note needs an
   accepted status and a recorded decision.

4. **Session checklist and board** — refresh `.osp/plan.md` with Task / Spec /
   Board / Stage / Type / Owner / Attention budget, and mirror the Spec criteria.
   Keep the board row `doing`; update `.osp/state.md`.

5. **Role cast** — read `roles/<id>/role.toml` and `SKILL.md` for the 1–4
   roles you are considering. Do not load a role you have not read. `am` and
   `algo-designer` are active; `dev` and `osp-architect` are retired. If no role
   fits, create `roles/<new-id>/` with `role.toml`, `SKILL.md`, and an empty
   `worklog.jsonl`.

6. **Capability routing** — read `.osp/capabilities.md`; record Required and
   Optional in `.osp/plan.md`. If a required capability is missing, report
   `BLOCKED: missing <capability>` and stop. Never substitute an OSP
   re-implementation.

7. **Dispatch** — L0: one self-contained brief at a time to a sub-agent; L1:
   run `/osp-dispatch` with `scripts/osp_brief.py` and Orca workers. The brief
   names the target, change, constraints, editable scope, done evidence,
   context references, and execution machine. Record the dispatch with
   `scripts/osp_events.py worker-start` (worklog + board `dispatch=<session_ref>`).
   The executor must not run `git add`, `git commit`, `git push`, `reset`,
   `checkout`, or `--no-verify`.

8. **Execute** — the engineer runs TDD (RED → GREEN) using the
   `old-school-programming` skill. The commit gate: write
   `.osp/commit-request.json` with role / item / session / message / files /
   evidence, approve it, stage exactly the listed files, and commit. A refusal is
   expected behaviour, not something to bypass.

9. **Review** — the reviewer independently verifies the diff, the Spec criteria,
   and the evidence, then records the verdict in the worklog. The AM does the
   first pass on the local branch diff: scope, files, evidence, conflicts.

10. **Merge** — run `/osp-merge`: `scripts/osp_merge_gate.py check` (branch,
    evidence, scope, conflicts, clean main), then the mandatory merge ticket;
    the client approves; the AM merges locally with `--no-ff` and records it.
    Local branches only — no PR, never auto-merge.

11. **Accept** — the reviewer evidence gate plus the client acceptance gate, per
    the type matrix. The AM signs neither gate, except the Feature route's
    reversible small changes when review is skipped; one-way doors and T-large
    never skip review.

12. **Writeback and close** — update the primary document, append the docs index
    event, append the worklog, refresh the digest if the structure changed,
    check off every criterion in the Spec and `.osp/plan.md`, then move the board
    row to `done` only when both gates pass.

13. **Report** — the work item, commit hashes, worklog paths, attention touches
    used versus budget, and remaining risks.

14. **Never argue with the evidence gate** — if the Stop hook bounces the
    wrap-up, finish the unchecked criteria or mark stale ones updated; never
    bypass.

Role packages live in `roles/<id>/`. The AM schedules and records;
specialists own content; the client owns product, architecture, algorithm, merge,
and acceptance. Attention tickets, slots, and checkpoints live in
`/osp-attention`. Shared contracts live in `protocol.md` and `triage.md`; the
Feature lanes live under `routes/`.
