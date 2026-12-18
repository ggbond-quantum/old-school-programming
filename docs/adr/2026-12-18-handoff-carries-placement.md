---
id: adr-2026-12-18-handoff-carries-placement
type: adr
work_item: K143
status: accepted
supersedes: null
owner: am
created: 2026-12-18
---

# ADR: The handoff carries placement (brief working directory + cd-first self-check)

- Date: 2026-12-18
- Status: accepted (client confirmed the fix plan in the K143 framing conversation)
- Amends: [ADR 2026-12-10 Orca-native placement](2026-12-10-orca-native-placement.md)
  (premise correction and placement-handoff rules only; the receipt-following
  and self-check decisions stand)

## Context

Observed failure: a bot receiving an Orca handoff runs its shell in the bot's
default workspace (e.g. `C:\Users\fred\.orca\bots\architect-2`), not the item
worktree, so every relative dispatch command fails. Verified against the
installed Orca CLI: `send` has no worktree/cwd flag; `--item <n>` only routes
the mail to the chat that already owns the item, and `--chat new` opens in the
bot's own folder. ADR 2026-12-10 rejected "handoff has no worktree" on the
premise that "bots bind to worktrees" — that premise is false. Three gaps turn
it into a failure: `osp_brief.py`'s `--placement` was optional and defaulted
to the path-less placeholder `worktree: set by the dispatching lead`; the
`orca worktree create` receipt path stayed only in the sending lead's worklog;
and the placement self-check assumed the cwd was already the worktree, so it
could fail but never recover placement.

## Decision

1. The dispatching lead passes the `orca worktree create` receipt's absolute
   path as `--placement` to `osp_brief.py`; the brief renders a
   `## Working directory` section (absolute path + cd-first instruction) as
   its first task line. `osp_brief.py` refuses a brief whose placement is
   missing, relative, or nonexistent.
2. The receiving role's placement self-check starts with `cd <brief Working
   directory>`, then runs
   `python scripts/osp_dispatch_check.py --item K<n> --worktree <receipt>`.
   "Wrong checkout → switch or ask" becomes: cd to the brief's path; ask the
   user only when that path does not exist.
3. `osp_dispatch_check.py` resolves its root as `--root` → `--worktree`
   receipt → `TRAE_PROJECT_DIR` → cwd, and when `.osp/plan.md` is missing it
   prints a
   directed hint (cd to the brief's Working directory and re-run with
   `--worktree`).
4. The K89/K90 OSP-side path contract (Worktree root, same-drive rule, C:
   refusal) is not restored.

## Plain-language summary (mandatory, ≤ 150 words)

When the PM sends work to a specialist bot, Orca opens that bot in its own
home folder, not in the task's worktree — so the bot's commands fail because
the files they reference are not there. The old decision assumed Orca would
place the bot correctly; this check of the Orca command help proved it does
not. The fix is small: the dispatching lead must now put the exact worktree
path into the task brief, and the brief tells the receiving bot "change into
this folder before doing anything." The placement self-check then runs from
that folder and, if something is still wrong, says exactly where to go. We do
not bring back the old drive-and-root rules. The cost is one required
argument per brief; the benefit is that handoffs land where the work is.

## Alternatives considered

- Bind the chat via an Orca flag — why not chosen: `send` has no
  worktree/cwd flag (verified against the installed CLI help).
- Restore the K89/K90 OSP path contract — why not chosen: duplicates Orca
  placement and was cut deliberately by K94; it never fixed cwd.
- Rely on `--item` chat ownership to set the terminal directory — why not
  chosen: unverified and contradicted by the observed failure; routing mail
  is not placement.

## Consequences

- Positive: every bot handoff carries an absolute work area; the self-check
  becomes recoverable instead of circular; placement-less dispatch is refused
  mechanically.
- Negative / costs: `osp_brief.py` gains a required argument; leads must pass
  the receipt path (they already record it).
- Follow-ups: `osp-dispatch` SKILL/execution, `protocol.md` handoff bullet,
  and the placement/brief tests carry the rule (K143).
