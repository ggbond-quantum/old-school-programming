---
name: osp-project-context
description: 'Set up, adopt, refresh, or audit the repository agent instructions in the committed .osp/context/project-context.md, recording only commands that were run. Use when the user asks to set up project context, refresh agent instructions, or record an agent mistake as a pitfall.'
---

# OSP Project Context

Produce and maintain one small, verified instruction block for agents working in
this repository. The repository supplies the facts; the user supplies the rules
(governance, security, standards). Every write needs approval. Never commit.

## Intents

| Intent | When | What happens |
|---|---|---|
| `setup` | No target, or only an empty scaffold | Build the block from scan and interview |
| `adopt` | Content exists but no managed block | Treat existing text as the baseline; ledger every instruction |
| `refresh` | A managed block exists | Re-verify, prune, propose removals |
| `record` | The user reports an agent mistake | Capture one observed mistake as a pitfall |
| `audit` | Periodic re-check | Path-check every claim; audit ends smaller or equal |

If the stated intent contradicts the files, surface the conflict and confirm.
Never silently obey a contradictory `setup` on a file with content.

## Inputs and target

- **Target:** `.osp/context/project-context.md` (committed, not runtime state),
  with the managed block between `<!-- osp:project-context:start -->` and
  `<!-- osp:project-context:end -->`.
- **Repository sources:** `README.md`, `pyproject.toml`, `scripts/`,
  `docs/README.md`, `roles/`, `skills/`, `.trae/rules/osp-core.md`,
  `.trae/hooks.json`.
- **User sources:** policies, security rules, coding standards, frozen areas,
  handbooks, wikis, MCP knowledge bases. Note paths; read them after the scan.
- **Generated context:** reflect structure, not assumptions.

## Procedure (setup, adopt, refresh)

1. **Assess and report.** Read the target, rule files, `docs/README.md`, and
   notes. Open a ledger: one entry per section or independently meaningful
   instruction, marked `retain | rewrite | relocate | automate | delete`, with
   reason, evidence, risk if removed, destination, and approval flag. Existing
   text is the baseline, never material to discard. Setup with no target opens
   no ledger.
2. **Ask what they bring.** Governance, security, coding standards, frozen
   areas, and outside documents; greenfield makes this the whole content. At
   most eight questions in one batch.
3. **Discover and verify.** Read `README.md`, `pyproject.toml`, `scripts/`, and
   `docs/README.md`; run `/osp-init` to refresh `architecture.md`,
   `git-summary.md`, and `receipt.json`, then read the digest. Path-check every
   file a line names; read the script or hook a command claim depends on.
4. **Run every command you intend to record.** Capture real output and date; a
   failing command is recorded as failing with its error, never smoothed into a
   passing line. An unrun command does not enter the block.
5. **Interview only the gaps.** What agents keep getting wrong, what is off
   limits, what a domain term means, why a constraint exists. Never ask what a
   scan or `docs/README.md` answers. A mistake caught in this session is
   observed evidence; offer it. At most eight questions; fewer is better.
6. **Show the block and the ledger.** Present the complete managed block, every
   child block, and the settled ledger. On approval, splice only between the
   markers; text outside them changes only through a ledger entry the user saw.
7. **Fill provenance.** Today's date and `git rev-parse --short HEAD`; a dirty
   tree is stated, since the SHA describes the last commit.
8. **Close.** What went in, what was left out and why, how it loads, and the
   maintenance rule: re-run after a structural change and `record` the moment an
   agent gets something wrong.

Prefer a hook, lint rule, or CI check over prose: `.trae/hooks.json` enforces
boundaries, `evals/` holds executable policy cases, `tests/` holds regression
checks. A declined check becomes the fallback line.

## The file shape

```markdown
<!-- osp:project-context:start -->
# Project context (OSP)

> Provenance: <yyyy-mm-dd> · commit <short sha>. Maintained by osp-project-context.

## Running and verifying
- `<verify command>` — <what passes> (run <yyyy-mm-dd>).
- Read `roles/<id>/SOUL.md` and `SKILL.md` directly; there is no role server.

## Policy
- Small runnable steps with what / what the code does / what success looks like.
- Stop Ladder: unrequested, unnecessary, unsupported, or skippable work is
  reported, not built.
- Report hook blocks with their reason code; never bypass silently.

## Conventions
- Durable docs follow `docs/README.md`; one living PRD/phase set, date-named TRD
  directories, single-file ADRs/Specs.
- Roles are `roles/<id>/SOUL.md`, `SKILL.md`, and worklogs; no database index.

## Pitfalls
- <a mistake observed in this repository, with its evidence>.

## Where things are
- `scripts/` — hooks, init, board, commit gate, installer, package.
- `docs/` — durable documents; `.osp/context/` — generated digests and this file.
<!-- osp:project-context:end -->
```

The sample is filled from this repository's evidence; never copy a line into
another repository without re-running it.

**Loading:** no role package reads this file automatically. To make a role use
it, list the path in that role's `--context` excerpts at dispatch, or reference
it from a selected worklog record (`.osp/context/manifests/<role>.json`).

## Record

Capture one observed mistake as it happens: the task, mistake, correction, and
evidence.

1. Check whether an existing line covers it; if yes, point at it and stop.
2. One occurrence is noted in the conversation; a recurring or costly mistake
   earns a line — an exact invocation under **Running and verifying** for a
   command error, otherwise a pitfall.
3. Show the diff and wait for approval.
4. If mechanically preventable, propose the hook, lint rule, or CI check.

## Refresh and audit

Refresh uses the same procedure with step 1 as a diff: re-run `/osp-init`,
re-verify every path and command, and run
`git log --diff-filter=DR --name-only` since the provenance SHA to find deleted
or renamed referenced files. Update or remove lines whose evidence is gone; every
removal is a ledger entry shown before writing. Never re-ask what a prior run
settled.

Audit re-checks every caveat, path, pointer, and command claim against the script
that runs it; ask of every line whether removing it changes agent behavior.
Failing lines are fixed, moved behind an observable trigger, or become ledger
entries. A policy or pitfall goes only when the thing it guards is gone or the
user retires it.

## Done and evidence

- The managed block exists with provenance (date and SHA), or the user aborted.
- Every recorded command was run in this setup with its real result; failures
  are marked as failures.
- The ledger was shown and settled; the user approved the write; no instruction
  is duplicated from another loaded file without a pointer.

Evidence is the command outputs, the path-checked file list, the ledger, and
`git status --short .osp/context/project-context.md`.

## Boundaries

- Never commit; never write a guessed command as fact (an unrun command is an
  explicit TODO).
- No secrets, credentials, or private facts; personal rules belong in personal
  agent settings.
- Keep the block small; what `README.md`, `pyproject.toml`, or `docs/README.md`
  already states stays out.
- Do not delete existing text without one ledger entry: it is wrong, duplicated
  and loaded elsewhere, now enforced by a check, or retired by the user.
