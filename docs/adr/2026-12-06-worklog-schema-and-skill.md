---
id: adr-2026-12-06-worklog-schema-and-skill
type: adr
work_item: K68
status: proposed
supersedes: null
owner: architect
created: 2026-12-06
---

# ADR: Worklog schema v2 and the dedicated osp-worklog skill

- Date: 2026-12-06
- Status: accepted

## Context

Worklog rules live in three places with three record generations already on
disk: `docs/README.md` documents five fields; `scripts/osp_events.py` writes
nine (`item`, `session_ref`, `evidence`, `decision` included); real 2026-10-28
records carry a `run_id` that neither documents. `commit_hash` appears as a
40-char hash, a 7-char prefix, or `null`. No skill owns the worklog: writers,
readers, and discipline are spread across `osp_events.py`, `osp_brief.py`,
`osp_metrics.py`, `protocol.md`, and the worklog-first injection ADR
([2026-12-05](2026-12-05-worklog-first-injection.md), accepted — its "records
are history, not config" stance is carried forward, not relitigated).

## Decision

1. **A dedicated `osp-worklog` skill** owns the worklog contract: format schema,
   write discipline, consumption contract, the `role: am` two-commit checklist,
   and a rendered-sample appendix (one delivery + one decision record).
   `docs/README.md` keeps a short section and links to the skill.
2. **Schema v2 is frozen** (writer auto-fills machine fields; humans never hand-fill
   `role_id` / `orca_session_id` / `worktree_id`):

   | Field | Req | Rule |
   |---|---|---|
   | `date` | yes | ISO 8601 local time to the minute, `YYYY-MM-DDTHH:MM`, no timezone suffix |
   | `role_id` | yes | derived by the writer from the file path |
   | `item` | yes | kanban row id; `ad-hoc` when none |
   | `summary` | yes | ≤ 3 sentences, what was produced only |
   | `files` | yes | repo-relative paths, ≤ 8 entries |
   | `commit` | delivery | artifact commit, ≥ 7-char prefix (renamed from `commit_hash`) |
   | `evidence` | delivery | test command + result |
   | `session` | no | referenced primary document path (Spec/PRD/ADR/Note) |
   | `spec` | no | acceptance document path; may equal `session` |
   | `orca_session_id` | no | Orca session id; empty on L0 (replaces `session_ref`) |
   | `worktree_id` | no | `<repoId>::<path>` or `folder:<id>`; empty on L0 |
   | `decision` | no | decision records only; a non-empty `decision` marks a decision record |

3. **Three-way write discipline (advisory)**: `summary` = what, `evidence` =
   proof, `files` = where. No `type` enum — an empty-vs-set `decision` is the
   only marker. No rotation, no query tooling; the injection selectors, weekly
   metrics, and `evidence_for_commit()` remain the only sanctioned consumers.
4. **Dual-read compatibility, no migration**: consumers resolve
   `commit`/`commit_hash`, `orca_session_id`/`session_ref`, and minute-stamp vs
   date-only `date` through one shared helper; legacy records (including
   `run_id`) are never rewritten or backfilled.
5. **The two-commit convention stays advisory**: artifact commit, then a worklog
   record referencing its hash, checked via the skill checklist — no mechanical
   gate, so `role: am` and docs-only commits stay unblocked.

## Plain-language summary (mandatory, ≤ 150 words)

A worklog is a role's receipt book. From now on every receipt has a fixed set
of lines: when (to the minute), who (role id), which work item, what was
produced (three sentences max), which files changed, the commit hash, and the
proof (test command plus result). Machine fields — who, Orca session, worktree —
are filled in automatically; you never type them. A receipt without a commit
and proof is a decision note: it carries a `decision` line instead. Old
receipts written in earlier formats stay exactly as they are; the reading code
understands both old and new shapes through one shared helper, and nothing old
is rewritten. The rules move into one skill (`osp-worklog`) so writers, the
injection system, and the weekly report all quote the same page. Writing stays
advice-and-checklist, not a gate — the commit gate already proves the evidence
link.

## Alternatives considered

- Fold the contract into `osp-workflow/protocol.md` — rejected: worklogs are
  cross-role shared assets, not one workflow's private protocol.
- Merge `session` and `spec` into one path field — rejected: a worker may cite
  a PRD while accepting against a Spec; the split is one cheap field.
- One-time migration of the 12 legacy files — rejected: minute precision cannot
  be recovered for old records; backfilling would fabricate data.
- Required `type` enum (`delivery/decision/review/escalation`) — rejected: no
  real consumer today; an empty/non-empty `decision` marks decision records at
  zero cost.
- Mechanically gate the worklog commit — rejected: false positives on
  `role: am` and docs-only commits outweigh the guarantee.

## Consequences

- Positive: one authoritative schema page; consumers survive old and new
  records; the Orca identity fields make L1 briefs self-describing; the
  evidence chain (`item` + `commit` prefix) keeps working unchanged.
- Negative / costs: `osp_events.py` writer changes plus a dual-read helper;
  three consumers and their tests need updating; two fields (`session_ref`)
  die and must be swept from docs.
- Follow-ups: if cross-role selection or rotation becomes real, extend from
  this schema rather than forking it.
