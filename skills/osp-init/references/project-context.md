# OSP Project Context

One small, verified instruction block for agents. The repository supplies
facts; the user supplies rules (governance, security, standards). Every write
needs approval. Never commit.

## Intents

| Intent | When | What happens |
|---|---|---|
| `setup` | No target, or only an empty scaffold | Build the block from scan and interview |
| `adopt` | Content exists but no managed block | Existing text is the baseline; ledger every instruction |
| `refresh` | A managed block exists | Re-verify, prune, propose removals |
| `record` | The user reports an agent mistake | Capture one observed mistake as a pitfall |
| `audit` | Periodic re-check | Path-check every claim; end smaller or equal |

If the stated intent contradicts the files, surface the conflict and confirm.

## Inputs and target

Target: `.osp/context/project-context.md` (committed, not runtime state);
managed block between `<!-- osp:project-context:start -->` and
`<!-- osp:project-context:end -->`. Repository sources: `README.md`,
`pyproject.toml`, `scripts/`, `docs/README.md`, `roles/`, `skills/`,
`.trae/rules/osp-core.md`, `.trae/hooks.json`. User sources: policies, security
rules, standards, frozen areas, handbooks, wikis, MCP knowledge bases; note
paths, read after the scan.

## Procedure (setup, adopt, refresh)

1. **Assess.** Read the target, rule files, `docs/README.md`, notes. Open a
   ledger: one entry per section/instruction, marked
   `retain | rewrite | relocate | automate | delete` with reason, evidence,
   removal risk, destination, approval flag. Setup with no target opens no
   ledger.
2. **Ask what they bring** (governance, security, standards, frozen areas,
   outside documents); greenfield makes this the whole content. At most eight
   questions per batch.
3. **Discover and verify.** Read the repository sources; run `/osp-init` to
   refresh the digests, then read them. Path-check every named file; read the
   script/hook behind each command claim.
4. **Run every command you intend to record**; capture real output and date. A
   failing command is recorded as failing; an unrun command never enters.
5. **Interview only the gaps**: recurring mistakes, off-limits areas, domain
   terms, why a constraint exists. Never ask what a scan or `docs/README.md`
   answers.
6. **Show block + ledger**; on approval, splice only between the markers.
   Outside text changes only through a ledger entry the user saw.
7. **Provenance:** today's date + `git rev-parse --short HEAD`; state a dirty
   tree.
8. **Close:** what went in, what was left out and why, how it loads, and the
   maintenance rule — re-run after a structural change; `record` the moment an
   agent gets something wrong.

Prefer a hook, lint rule, or CI check over prose: `.trae/hooks.json`, `evals/`,
`tests/`. A declined check becomes the fallback line.

## The file shape

```markdown
<!-- osp:project-context:start -->
# Project context (OSP)

> Provenance: <yyyy-mm-dd> · commit <short sha>. Maintained by osp-project-context.

## Running and verifying
- `<verify command>` — <what passes> (run <yyyy-mm-dd>).

## Policy
- <user-supplied governance, security, and stop rules>.

## Conventions
- <durable-doc and role conventions, with pointers to docs/README.md>.

## Pitfalls
- <a mistake observed in this repository, with its evidence>.

## Where things are
- `scripts/` — hooks, init, board, commit gate, installer, package.
- `docs/` — durable documents; `.osp/context/` — digests and this file.
<!-- osp:project-context:end -->
```

Fill the sample from this repository's evidence; never copy a line into another
repository without re-running it. Loading: no role package reads this file
automatically — list the path in the role's `--context` excerpts at dispatch, or
reference it from a selected worklog record
(`.osp/context/manifests/<role>.json`).

## Record

Capture one observed mistake (task, mistake, correction, evidence). If an
existing line covers it, point at it and stop. A recurring or costly mistake
earns a line — an exact invocation under **Running and verifying** for a command
error, otherwise a pitfall. Show the diff, wait for approval; if mechanically
preventable, propose the hook, lint rule, or CI check.

## Refresh and audit

Refresh reuses the procedure with step 1 as a diff: re-run `/osp-init`,
re-verify every path and command, run `git log --diff-filter=DR --name-only`
since the provenance SHA for deleted/renamed files. Remove lines whose evidence
is gone via a shown ledger entry; never re-ask what a prior run settled. Audit
re-checks every caveat, path, pointer, and command against the script that runs
it; ask whether removing each line changes agent behavior. A policy or pitfall
goes only when its guarded thing is gone or the user retires it.

## Done and boundaries

Done: the block exists with provenance (date + SHA) or the user aborted; every
recorded command was run (failures marked); the ledger was
shown and settled; the write approved; no instruction duplicates another loaded
file without a pointer. Evidence: command outputs, the path-checked file list,
the ledger, `git status --short .osp/context/project-context.md`.

Never commit or write a guessed command as fact (unrun = explicit TODO); no
secrets or private facts; keep the block small — what the repository sources
already state stays out; delete existing text only via a ledger entry (wrong,
duplicated elsewhere, now enforced by a check, or retired by the user).