---
name: osp-workflow
description: 'The user-to-development workflow entry point. Walks a requirement or bug through intent mining → docs → role selection → file-based commit gate → JSONL work log → write-back. Uses roles, files, and hooks only; there is no server or terminal CLI. Use when starting any structured task.'
---

# OSP Workflow

Perform the following **in English**:

> **Rule:** OSP governs process, not domain knowledge. Domain work belongs to the domain skill/plugin/MCP; OSP records the handoff and the evidence.

0. **Line selection**: ask the user — or infer and confirm in one sentence — whether this is a NEW REQUIREMENT or a BUG.

1. **Requirement line** (new requirements; analyst hat — read `.osp/roles/r-analyst/SKILL.md` first):
   a. **Intent mining at one pause**: ask ALL clarifying questions in ONE batch (goal, users, boundaries, what "done" looks like). Do not start building before the user confirms — this is the HITL requirement-confirmation pause.
   b. **Size the task** (per docs/README.md): T-small → skip durable docs; T-medium → `/osp-doc plan` + `/osp-doc spec`; T-large → `/osp-doc prd` + `/osp-doc trd` + `/osp-doc spec` + plan.
   c. Create the docs via /osp-doc (architect hat for PRD/TRD structure: `.osp/roles/osp-architect/SKILL.md`); fill the Spec's acceptance criteria as a checkable `- [ ]` list.

2. **Bug line** (defects; engineer hat: `.osp/roles/engineer/SKILL.md`):
   a. **Reproduce first**: write a failing test or a minimal repro command (RED) before touching the fix.
   b. Fix following the old-school-programming skill: smallest correct change, one error at a time, no new features while red.
   c. Verify the test turns GREEN; report the red→green evidence to the user.

3. **Bootstrap the session checklist** (both lines): create or refresh `.osp/plan.md`:
   - `Task:` one line; `Stage:` one of `requirement → spec → dev → write-back`
   - Completion criteria mirrored from the active Spec as `- [ ]` checkboxes
   - Write-back items from the Spec's Write-back check
   Set the `Current task` line in `.osp/state.md`. Update `.osp/kanban.md` directly: add a backlog row when the task is missing, then set its status to `doing`. A done move is allowed only when every `- [ ]` criterion in the row's Spec is checked.

4. **Role cast** (1–4 roles):
   - Read `.osp/roles/<id>/role.toml` and `.osp/roles/<id>/SKILL.md` for the roles you are considering. Do not load a role you have not read.
   - Typical mapping: research/product discovery → `b-analyst`; PRD and sequencing → `pm`; UX flows → `ux-designer`; architecture/TRD → `architect`; implementation → `dev` or `engineer`; write-back/evidence → `reviewer`; role-package work → `builder`; repo-wide requirement mining → `r-analyst`; TRD/ADR structure → `osp-architect`.
   - If no existing role fits, create the package directly under `.osp/roles/<new-id>/` (`role.toml` + `SKILL.md` + empty `worklog.jsonl`), then re-read it.
   - State the cast in one line (ids + why) and ask the user to confirm. Do not start role work before the confirmation.

5. **Capability routing (mandatory)**:
   - Read `.osp/capabilities.md`. If it is missing, run the `/osp-init` skill first (it regenerates the table from a filesystem/config scan; no network).
   - Map the task to the capability domains and build `Required native capabilities` and `Optional`.
   - If a required capability is missing, report `BLOCKED: missing <capability>` and stop. Never substitute an OSP re-implementation.
   - Record both lists in `.osp/plan.md`.

6. **Set the session label**: one free-form string reused for the commit request and work log — the active Spec path (`docs/specs/<file>.md`) or `task:<slug>` for T-small.

7. **Export the role blueprint**:
   - Build the bundle by reading, not by a command: `.osp/roles/<id>/role.toml`, `.osp/roles/<id>/SKILL.md`, the last five `.osp/roles/<id>/worklog.jsonl` records, the last five ADRs, and the relevant `.osp/context/` excerpt.
   - Hand the bundle to whatever executes the work: Orca, a sub-agent, or manual execution. OSP never dispatches.
   - The executor must never run `git add`, `git commit`, `git push`, `reset`, `checkout`, or `--no-verify`.
   - If a role's preflight returns `BLOCKED: missing <capability>`, report it and stop that role.

8. **Gate every commit** (file + Git hook):
   - Before committing, write `.osp/commit-request.json`:
     ```json
     {
       "role": "<role-id>",
       "session": "<session>",
       "message": "<imperative subject>",
       "files": ["exact/staged/path"],
       "evidence": "<test command and result>",
       "status": "pending"
     }
     ```
   - Review the working tree and evidence. Approve only when tests are green and every file is in scope: change `status` to `"approved"`.
   - Stage exactly the listed files and run `git commit`. The installed Git hooks (`pre-commit`, `commit-msg`, `post-commit`) refuse a mismatched file set, an empty evidence field, or a mismatched message. A refusal is expected behaviour, not an error to bypass.
   - On failure, fix the work or update the request and re-approve. Never bypass the hook with `--no-verify`.

9. **Write the work log after each approved commit**: append one JSON line to `.osp/roles/<id>/worklog.jsonl`:
   ```json
   {"date":"YYYY-MM-DD","summary":"<what changed>","files":["a","b"],"commit_hash":"<hash>","session":"<session>"}
   ```
   Keep the file append-only. Do not write `.osp/roles/` or `.osp/roles.db`; those are legacy.

10. **Write-back close-out** (reviewer hat — read `.osp/roles/reviewer/SKILL.md`): execute the Spec's Write-back check — new decision → ADR; conventions/architecture changed → TRD; structure changed → `/osp-init`; then check off every criterion in BOTH the Spec and `.osp/plan.md` before declaring done. Set the kanban row to `done` only when the Spec has no unchecked `- [ ]`; never hand-wave the gate.

11. **Report**: the session label, each commit hash, each work-log path, and the remaining risks. There is no server to stop.

12. **Never argue with the evidence gate**: if the Stop hook bounces the wrap-up, finish the unchecked criteria or mark stale ones as updated — never bypass.

Role packages live in `.osp/roles/<id>/` (`role.toml` + `SKILL.md` + `worklog.jsonl`); their menu actions point at local skills in `skills/osp-*/`. Read a role bundle only when the task needs it. Orca owns execution; OSP owns roles, work logs, documents, gates, and explanations. Module analysis is the external TopoCodology CLI (`topo`).
