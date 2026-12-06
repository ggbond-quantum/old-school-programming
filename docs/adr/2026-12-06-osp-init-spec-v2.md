---
id: adr-2026-12-06-osp-init-spec-v2
type: adr
work_item: K73
status: accepted
supersedes: null
owner: architect
created: 2026-12-06
---

# ADR: osp-init v2 — integrity checker, safe paths, and never-fail degradation

- Date: 2026-12-06
- Status: accepted

## Context

`osp-init` is the first command in an empty or unfamiliar repository: the
SessionStart hook sends the user to it when `.osp/` state is absent
([osp_hook.py](../../scripts/osp_hook.py)). The current skill is six numbered
steps that mix execution, reporting, and boundaries. Three probes exposed
problems: (1) in a directory with no git, the script printed that it had
distilled history into `git-summary.md` although no file was written; (2) a
malformed or BOM-prefixed `contract.json` raised an uncaught
`JSONDecodeError` and exited 1, contradicting the "init never fails"
constraint; (3) the receipt recommended an import-level TopoCodology graph
even when the project contained zero files. The installed-payload layout adds
a fourth: `scripts/` lives in the OSP payload, not in the target project, so
the skill's `python scripts/osp_init.py` is not reliably resolvable.

## Decision

1. `osp-init` is a state bootstrapper, not a project scaffolder: it creates or
   refreshes `.osp/` only.
2. Add a read-only, standard-library `scripts/osp_check.py` that verifies
   existence, parseability, and minimal schema of init-owned state. It is
   imported by `osp_init.py` for preflight classification and postflight
   verification, and can run standalone with `--root` / `--json`. It never
   repairs, deletes, or writes.
3. Init degrades instead of failing: an unreadable `contract.json` is left
   untouched, the mode is treated as OBSERVING in memory and reported
   "unverified"; missing git is reported as skipped, never as written. The
   only hard failure is an `.osp` that cannot be created or written at all.
4. Paths are safe by default: an `.osp` that is a symlink or a regular file is
   refused. The script resolves its payload via `.osp/install.json`'s
   `osp_root`, then project-local `scripts/`, then the plugin-relative
   `../../scripts/`, and stops with a clear message if none exist.
5. The skill gains a fixed output skeleton, a state-based handoff, and a
   `Never` section; it no longer recommends `/osp-arm` on first initialization.

## Plain-language summary (mandatory, ≤ 150 words)

`/osp-init` is what a beginner runs in a brand-new or unfamiliar project. Today
it mostly works, but it can claim it saved a git summary that does not exist,
crash if one state file is malformed, and suggest a dependency graph for an
empty folder. This decision makes the command honest and predictable: a
separate read-only checker says whether the state folder is complete, healthy,
or broken; the command reports exactly what it wrote, preserved, and skipped; a
damaged file is never overwritten; and unsafe paths are refused. The cost is one
new small script and a rewritten skill document. The benefit is that the first
command a beginner runs either succeeds with a truthful report or stops with a
clear, fixable reason.

## Alternatives considered

- Keep the six-step prose and fix only wording — rejected: the false git claim
  and the crash are behavior defects that wording cannot fix.
- Fold the checker into `osp_init.py --check` — rejected: init would both write
  and judge its own output, and other commands could not reuse the check.
- Require project-local `scripts/` — rejected: the installed payload does not
  copy scripts into the target project.
- Follow a symlinked `.osp` — rejected: it can write state outside the project,
  violating the no-accidental-write constraint.

## Consequences

- Positive: honest first-run output; a reusable integrity check; no crash on
  malformed state; safe path resolution.
- Negative / costs: one new script and one new test module; the skill gains a
  preflight and a larger document.
- Follow-ups: `/osp-status` may call the checker later; older installed payloads
  without the checker degrade with a warning, not a failure.
