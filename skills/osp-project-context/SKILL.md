---
name: osp-project-context
description: 'Set up, adopt, refresh, or audit the repository agent instructions in the committed .osp/context/project-context.md, recording only commands that were run. Use when the user asks to set up project context, refresh agent instructions, or record an agent mistake as a pitfall.'
---

# OSP Project Context

Produce and maintain one small, verified instruction block for agents working in this repository. The repository supplies the facts; the user supplies the rules — governance, security, standards. Every write needs approval. Never commit.

## Intents

| Intent | When | What happens |
|---|---|---|
| `setup` | No `.osp/context/project-context.md`, or only an empty scaffold | Build the block from scan and interview |
| `adopt` | A context file has content but no managed block | Treat existing text as the baseline; ledger every instruction |
| `refresh` | A managed block exists | Re-verify, prune, and propose removals |
| `record` | The user reports a mistake an agent made | Capture one observed mistake as a pitfall |
| `audit` | Periodic re-check | Path-check every claim; audit ends smaller or equal |

If the user's stated intent contradicts what the files show, surface the conflict and confirm. Never silently obey a contradictory `setup` on a file with content.

## Inputs and target

- **Target:** `.osp/context/project-context.md` (committed; it is not runtime state). Its managed block sits between `<!-- osp:project-context:start -->` and `<!-- osp:project-context:end -->`.
- **Repository sources:** `README.md`, `pyproject.toml`, `scripts/`, `docs/README.md`, `roles/`, `skills/`, `server/`, `commands/`, `.trae/rules/osp-core.md`, `.trae/hooks.json`.
- **User sources:** policies, security rules, coding standards, frozen areas, handbooks, wikis, MCP knowledge bases. Note paths; read them after the scan.
- **Generated context:** reflect structure, not assumptions.

## Procedure (setup, adopt, refresh)

1. **Assess and report.** Read the target, the rule files, `docs/README.md`, and any notes. Open a ledger: one entry per section or independently meaningful instruction, marked `retain | rewrite | relocate | automate | delete`, with its reason, evidence, risk if removed, destination, and approval flag. Existing text is the baseline, never material to discard. Setup with no target opens no ledger.
2. **Ask what they bring.** Governance, security, coding standards, frozen areas, and outside documents. Greenfield: this is the whole content. Keep it to one batch of at most eight questions.
3. **Discover and verify.** Read `README.md`, `pyproject.toml`, `scripts/`, and `docs/README.md`. Then run `python scripts/osp_init.py` to refresh `.osp/context/architecture.md`, `git-summary.md`, and `receipt.json`; read the refreshed architecture digest. Path-check every file a line will name. Read the script or hook a command claim depends on before writing it.
4. **Run every command you intend to record.** Capture the real output and the date. A command that fails is recorded as failing, with the observed error — never smoothed into a passing line. If a command has not been run in this setup, it does not enter the block.
5. **Interview only the gaps.** What agents keep getting wrong, what is off limits, what a domain term means, why a constraint exists. Never ask what a scan or `docs/README.md` already answers. A mistake caught in this session is observed evidence; offer it. Batches of at most eight; fewer is better.
6. **Show the block and the ledger.** Present the complete managed block, every child block, and the settled ledger. A replacement block alone hides what the user loses. On approval, splice only between the markers; text outside them changes only through a ledger entry the user has seen.
7. **Fill provenance.** Today's date and `git rev-parse --short HEAD`. If the working tree is dirty, say so; the SHA describes the last commit, not uncommitted edits.
8. **Close.** What went in, what was left out and why, how it loads, and the maintenance rule: re-run after a structural change, and `record` the moment an agent gets something wrong.

Prefer a hook, lint rule, or CI check over prose: `.trae/hooks.json` enforces boundaries, `evals/` holds executable policy cases, `tests/` holds regression checks. If a check is proposed and declined, the line becomes the fallback.

## The file shape

```markdown
<!-- osp:project-context:start -->
# Project context (OSP)

> Provenance: <yyyy-mm-dd> · commit <short sha>. Maintained by osp-project-context.

## Running and verifying
- `node scripts/roleloader.mjs serve` — starts the role server; check `status` first, since `sync`, `list`, and `load` fail without it.
- `node scripts/roleloader.mjs sync` — indexes `roles/*/role.toml`; ends with `N roles, E errors`.
- `node scripts/roleloader.mjs load pm --json` — profile, menu, latest logs, ADRs, context excerpt.
- `python scripts/osp_board.py list` — kanban table plus per-status counts.
- `node --test tests/roleloader.test.mjs` — 6 pass, 0 fail (run <yyyy-mm-dd>).
- `python evals/run_evals.py` — 13 passed, 0 failed (run <yyyy-mm-dd>).
- `uv run pytest -q` — 13 failed, 19 passed (run <yyyy-mm-dd>); see Pitfalls.

## Policy
- Small runnable steps; each step states what it does, what the code does, and what success looks like.
- Stop Ladder: unrequested, unnecessary, unsupported, or skippable work is reported, not built.
- Relay hook blocks with their reason code; never bypass silently.

## Conventions
- Durable docs: single files for Plan, ADR, and Spec; date-named directories for PRD and TRD; tiers in `docs/README.md`.
- Roles: `roles/<id>/role.toml` plus `SKILL.md`; `.osp/roles.db` is a rebuildable index.
- Skills: `skills/osp-*/SKILL.md` with `name: osp-*` frontmatter.

## Pitfalls
- Role ids without a folder under `roles/` are stale index rows; never use or edit them.
- The Python suite fails on tests that still name retired role ids; never call the repo green without running it.
- `.osp/plan.md`, `.osp/state.md`, and `docs/intent/` are gitignored; do not cite them as committed evidence.

## Where things are
- `scripts/` — hooks, init, bootstrap, graph, eval, board, role loader.
- `server/` — FastAPI role server over `.osp/roles.db`.
- `docs/` — durable documents; `.osp/context/` — generated digests and this file.
<!-- osp:project-context:end -->
```

The sample is filled from this repository's observed evidence; never copy a line into another repository without re-running it.

**Loading:** no role package reads this file automatically; role bundles carry the `architecture.md` excerpt. To make a role use it, add `file:.osp/context/project-context.md` to that role's `persistent_facts` with `osp-customize`. Otherwise it is the committed reference that humans and agents read on demand.

## Record

Capture one observed mistake as it happens: the task, the mistake, the correction, and the evidence.

1. Check whether an existing line already covers it; if yes, point at it and stop.
2. One occurrence is noted in the conversation; a recurring or costly mistake earns a line now — an exact invocation under **Running and verifying** when it is a command error, otherwise a pitfall.
3. Show the diff and wait for approval.
4. If the mistake is mechanically preventable, propose the hook, lint rule, or CI check instead.

## Refresh

Same procedure, with step 1 as a diff. Re-run `python scripts/osp_init.py`, re-verify every path and command, and run `git log --diff-filter=DR --name-only` since the provenance SHA to find referenced files that were deleted or renamed. Update or remove lines whose evidence is gone. Every removal is a ledger entry shown before writing. Never re-ask what a prior run settled; the interview shrinks to what changed.

Adoption follows the same path against text this skill has never managed: the full interview applies, and the ledger is the run's main output. No instruction lives in two loaded files; a duplicate is kept once and both entries settle on that decision.

## Audit

Re-check every caveat, path-check every file, follow every pointer, and re-run the commands. Ask of every line whether removing it would change agent behavior. Verify each command claim against the script that runs it. Failing lines get fixed, moved behind an observable trigger, or become ledger entries.

A policy or pitfall goes only when the thing it guards is gone or the user retires it. "Nothing failed lately" is not grounds.

## Done and evidence

- The managed block exists with provenance (date and SHA), or the user explicitly aborted.
- Every recorded command was run in this setup, with its real result; failures are marked as failures.
- The ledger was shown and settled; the user approved the write.
- No instruction is duplicated from another loaded file without a pointer.

Evidence is the command outputs, the path-checked file list, the ledger, and `git status --short .osp/context/project-context.md`. Never claim green tests without the run.

## Boundaries

- Never commit.
- Never write a guessed command as fact; an unrun command is an explicit TODO, not a verified line.
- No secrets, credentials, or private facts.
- Keep the block small; what `README.md`, `pyproject.toml`, or `docs/README.md` already states stays out.
- Do not delete existing text without one ledger entry: it is wrong, duplicated and loaded elsewhere, now enforced by a check, or retired by the user.
- Personal rules belong in personal agent settings, not the team's committed context.
