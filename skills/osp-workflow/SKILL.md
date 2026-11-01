---
name: osp-workflow
description: 'The user-to-development workflow entry point. Walks a requirement or bug through intent mining → docs → role dispatch → commit gate → work log → write-back. Starts the local role server when needed, loads or creates roles, dispatches one sub-agent per role, and asks the user before stopping the server. Use when starting any structured task.'
---

# OSP Workflow

Perform the following **in English**:

> **Rule:** OSP governs process, not domain knowledge. Domain work belongs to the domain skill/plugin/MCP; OSP records the handoff and the evidence.

0. **Line selection**: ask the user — or infer and confirm in one sentence — whether this is a NEW REQUIREMENT or a BUG.

1. **Requirement line** (new requirements; analyst hat — read `roles/osp-analyst/SKILL.md` first):
   a. **Intent mining at one pause**: ask ALL clarifying questions in ONE batch (goal, users, boundaries, what "done" looks like). Do not start building before the user confirms — this is the HITL requirement-confirmation pause.
   b. **Size the task** (per docs/README.md): T-small → skip durable docs; T-medium → `/osp-doc plan` + `/osp-doc spec`; T-large → `/osp-doc prd` + `/osp-doc trd` + `/osp-doc spec` + plan.
   c. Create the docs via /osp-doc (architect hat for PRD/TRD structure: `roles/osp-architect/SKILL.md`); fill the Spec's acceptance criteria as a checkable `- [ ]` list.

2. **Bug line** (defects; engineer hat: `roles/engineer/SKILL.md`):
   a. **Reproduce first**: write a failing test or a minimal repro command (RED) before touching the fix.
   b. Fix following the old-school-programming skill: smallest correct change, one error at a time, no new features while red.
   c. Verify the test turns GREEN; report the red→green evidence to the user.

3. **Bootstrap the session checklist** (both lines): create or refresh `.osp/plan.md` in the documented format:
   - `Task:` one line; `Stage:` one of `requirement → spec → dev → write-back`
   - Completion criteria mirrored from the active Spec as `- [ ]` checkboxes
   - Write-back items from the Spec's Write-back check
   Also set the `Current task` line in `.osp/state.md` (it mirrors the kanban doing row). Update the `Stage:` line as you progress.
   Also ensure the task has a kanban row: `osp board-add "<task>" --spec <spec path>` in an installed environment (repo checkout: `python scripts/osp_board.py add "<task>" --spec <spec path>`) if it is not on the board yet, then `osp board-move <id> doing` (repo checkout: `python scripts/osp_board.py move <id> doing`).

4. **Runtime preflight, then start the role server (only if it is down)**:
   - Preflight: `osp status` in an installed environment (repo checkout: `node scripts/roleloader.mjs status`). If no runtime resolves — no `runtime_dir`, no `OSP_RUNTIME_DIR`, no `osp` shim on `PATH`, and no `server/__main__.py` in the checkout — dispatch is offline: report `BLOCKED: role server runtime missing`, record the deviation in `.osp/state.md`, and continue only with board, init, docs, and reviews. Never dispatch a sub-agent and never approve or commit without the server.
   - Report `osp version` for an installed runtime or `python cli/osp.py version` for a repo checkout. A source/installed version difference is evidence to report, not permission to reinstall or upgrade OSP. Installation happens only when the user explicitly requests it; for Trae integration use `osp install <project> --agent trae` (`trae` is currently the only supported agent).
   - If it is not running, start it in the foreground in a persistent terminal: `osp serve --foreground --data <project>` in an installed environment (repo checkout: `node scripts/roleloader.mjs serve --foreground`) and remember `startedByWorkflow = true`; otherwise `startedByWorkflow = false` and reuse the running server. Foreground does not detach: it blocks that terminal until the server stops, so keep the terminal open and run the remaining steps in another terminal. Sandboxed hosts reclaim a detached server child as soon as the launching command exits, so a non-foreground serve can report ready and be gone by the next call: if `osp status` immediately says the server is not running after a successful serve, switch to `--foreground`.
   - Run `osp sync` (repo checkout: `node scripts/roleloader.mjs sync`); require `0 errors` and report the role count to the user.
   - For steps 5–10, in an installed environment use the `osp` equivalents of every `node scripts/roleloader.mjs <verb>` shown below (`osp roles` for `list`; the other verbs keep their names); a repo checkout keeps the script form.

5. **Select the role cast from the user's prompt** (1–4 roles):
   - Run `node scripts/roleloader.mjs list` and `load <id> --json` only for the roles you are considering.
   - Typical mapping: research/product discovery → `analyst`; PRD and sequencing → `pm`; UX flows → `ux-designer`; architecture/TRD → `architect`; implementation → `dev` or `engineer`; write-back/evidence → `reviewer`; role-package work → `builder`; repo-wide requirement mining → `osp-analyst`; TRD/ADR structure → `osp-architect`.
   - If no existing role fits, create one: `node scripts/roleloader.mjs new <id> --name "<Name>" --title "<Title>" --icon "<icon>"`, fill `roles/<id>/role.toml` and `SKILL.md`, then `sync` again.
   - State the cast in one line (ids + why) and ask the user to confirm. Do not dispatch before the confirmation.

5a. **Capability routing (mandatory)** — before opening a run and before dispatching:
   - Read `.osp/capabilities.md`. If it is missing, run `python scripts/osp_init.py` (or `python scripts/osp_capabilities.py`) first.
   - Map the task to the capability domains in the table and build two lists: `Required native capabilities` and `Optional`.
   - If a required capability is missing (its domain row is not `Available`), report `BLOCKED: missing <capability>` and stop before dispatching. Never substitute an OSP re-implementation.
   - Record both lists in `.osp/plan.md`. T-small tasks may execute directly, but they still run this routing and record the required capabilities.

6. **Open a workflow run**:
   ```bash
   node scripts/roleloader.mjs run-start --task "<one-line task>" --roles <id,id> --server-started
   ```
   Add `--server-started` only when step 4 started the server. Remember the returned `run_id`.

7. **Dispatch one sub-agent per role, sequentially**:
   - For each role, run `node scripts/roleloader.mjs load <id> --prompt` and capture the bundle.
   - Launch exactly ONE sub-agent per role (Agent tool, general-purpose). The sub-agent prompt must contain:
     - the role bundle and the role id;
     - the task slice and the exact files in scope (nothing else);
     - the `Required native capabilities` and `Optional` lists from step 5a, and the instruction to execute the role's `## Preflight (required)` before any work;
     - the requirement to follow `skills/old-school-programming/SKILL.md` (TDD, small runnable steps, evidence);
     - the prohibition: never run `git add`, `git commit`, `git push`, `reset`, `checkout`, or `--no-verify`;
     - the completion protocol:
       ```bash
       node scripts/roleloader.mjs request --role <id> --run <run_id> \
         --task "<slice>" --message "<imperative subject>" \
         --files "<a,b>" --evidence "<test command and result>"
       ```
       It must return the request id, the changed files, and the evidence, then stop.
   - If a role's preflight returns `BLOCKED: missing <capability>`, close the run as blocked: `node scripts/roleloader.mjs run-close <run_id> --status blocked` and report the blocker.
   - Wait for the sub-agent to finish before starting the next one. Roles run sequentially; never in parallel.

8. **Gate every commit** (main agent):
   - Run `node scripts/roleloader.mjs requests --status pending` and inspect the request (`files`, `evidence`, `diff_summary`).
   - Check the working tree and the evidence; approve only when tests are green and every file is in scope:
     ```bash
     node scripts/roleloader.mjs approve <request-id> --note "<why this is safe>"
     ```
   - On failure, reject and resume the same sub-agent with the findings:
     ```bash
     node scripts/roleloader.mjs reject <request-id> --note "<what must change>"
     ```
     Then have it fix and resubmit. Never approve on a promise; never bypass the gate.
   - The server commits exactly the listed files and returns the commit hash.

9. **Write the work log after each approved commit**:
   ```bash
   node scripts/roleloader.mjs log --role <id> --run <run_id> \
     --summary "<what changed>" --files "<a,b>" --commit <hash>
   ```
   This writes the database row and appends `.osp/roles/<id>/worklog.jsonl`.

10. **Close the run**:
    - All roles done: `node scripts/roleloader.mjs run-close <run_id> --status completed`.
    - A sub-agent is blocked or unrecoverable: `node scripts/roleloader.mjs run-close <run_id> --status blocked`, write no work log for the unfinished role, and report the blocker.

11. **Write-back close-out** (reviewer hat — read `roles/reviewer/SKILL.md`): execute the Spec's Write-back check — new decision → ADR; conventions/architecture changed → TRD; structure changed → `python scripts/osp_init.py`; then check off every criterion in BOTH the Spec and `.osp/plan.md` before declaring done. Then move the kanban row to done via `python scripts/osp_board.py move <id> done` — if it REFUSES, finish the listed criteria first; never hand-edit the board.

12. **Ask before stopping the server**: at the end, ask the user whether to stop the role server. On consent run `osp stop` in an installed environment (repo checkout: `node scripts/roleloader.mjs stop`); if the user declines, leave it running and tell them how to stop it later. Never stop a running server on your own: one machine server is shared by every registered project, so stopping it ends their sessions too. Report the run id, each approved commit hash, each work log, and the final run status, then end the conversation.

13. **Never argue with the evidence gate**: if the Stop hook bounces the wrap-up, either finish the unchecked criteria or mark stale ones as updated — never bypass. Never `git push`, `reset`, `checkout`, or `--no-verify` outside the server's commit gate.

Role packages live in `roles/<id>/` (`role.toml` + `SKILL.md`); their menu actions point at local skills in `skills/osp-*/`. Load a role bundle only when the task needs it, one role at a time. The workflow is deliberately sequential in M3: parallel agents, handoff files, and pull-claim remain future work.
