---
name: osp-worklog
description: 'The role worklog contract (.osp/roles/<id>/worklog.jsonl) — schema v2 field table, the three-way write discipline (summary = what, evidence = proof, files = where), the three sanctioned consumers, the never-rewrite rule for legacy generations, and the role: am two-commit checklist.'
---

# OSP Worklog

The worklog is a role's receipt book: `.osp/roles/<id>/worklog.jsonl`,
append-only JSON Lines, one record per performed unit of work. This skill owns
the contract — schema, write discipline, consumption, and the two-commit
checklist. Writers, the injection system, and the weekly report all quote this
page. The record rules here supersede the older five-field summary in
`docs/README.md`; `commit` replaces `commit_hash`, and `orca_session_id`
replaces `session_ref` (ADR [2026-12-06](../../docs/adr/2026-12-06-worklog-schema-and-skill.md)).

## 1. Schema v2

Every record carries exactly these fields:

| Field | Req | Rule |
|---|---|---|
| `date` | yes | ISO 8601 local time to the minute, `YYYY-MM-DDTHH:MM` (e.g. `2026-12-06T10:32`), no timezone suffix |
| `role_id` | yes | derived by the writer from the file path *(machine auto-filled — never hand-fill)* |
| `item` | yes | kanban row id; `ad-hoc` when none |
| `summary` | yes | ≤ 3 sentences, what was produced only |
| `files` | yes | repo-relative paths, ≤ 8 entries |
| `commit` | delivery | artifact commit, ≥ 7-char prefix (renamed from `commit_hash`) |
| `evidence` | delivery | test command + result |
| `session` | no | referenced primary document path (Spec/PRD/ADR/Note) |
| `spec` | no | acceptance document path; may equal `session` |
| `orca_session_id` | no | Orca session id; empty on L0 (replaces `session_ref`) *(machine auto-filled — never hand-fill)* |
| `worktree_id` | no | `<repoId>::<path>` or `folder:<id>`; empty on L0 *(machine auto-filled — never hand-fill)* |
| `decision` | no | decision records only; a non-empty `decision` marks a decision record |

The writer (`scripts/osp_events.py _append_worklog`) fills the machine fields
(`role_id`, `orca_session_id`, `worktree_id`) from the file path and the
dispatch context — there is no manual entry path for them.

## 2. Write discipline (advisory)

Who writes, and when:

- In a delivery item, each worker appends its record after its task with its
  files and evidence (a pre-commit record); after the post-review batch, the PM
  appends one batch record whose `commit` cites the artifact commit hashes.
- **Reviewer conclusions** are recorded per
  `skills/osp-workflow/protocol.md` (verdict and scope in the worklog, gate
  artifacts in the commit request).
- **Route-lead state changes** (dispatch, escalation, merge, L0 fallback,
  acceptance) are recorded as decision records.

The three-way rule: `summary` = what was produced (≤ 3 sentences, no
process narration), `evidence` = the proof (the real command and its result),
`files` = where it landed (repo-relative, ≤ 8 paths). A record without
`commit` and `evidence` is a decision note: it carries a non-empty `decision`
instead. There is no `type` enum — the empty-vs-set `decision` field is the
only marker.

## 3. Consumption contract

Records are history, not config. Exactly three sanctioned consumers exist:

1. **K65 injection selectors** via `scripts/osp_brief.py`
   (`.osp/context/manifests/<role>.json` with `tail`/`items`/`match`).
2. **Weekly metrics** via `scripts/osp_metrics.py` (worklog entry counts by
   date window).
3. **`evidence_for_commit()`** in `scripts/osp_events.py` — the commit-gate
   proof that matches a record by `item` + `commit` prefix.

Never rewrite a worklog: records are append-only history. Legacy generations
(the `run_id` era and the nine-field `session_ref` era) are read through one
dual-read helper, `scripts/osp_worklog.py`, which resolves
`commit`/`commit_hash`, `orca_session_id`/`session_ref`, and date-only vs
minute-stamp `date`. Legacy records are never migrated, backfilled, or
reformatted — old lines stay byte-for-byte as they were written.

## 4. Route-lead two-commit checklist (advisory)

No mechanical gate blocks a commit on a missing worklog record — the commit
gate already proves the evidence link. The route lead self-checks at each
checkpoint:

- [ ] The artifact commit exists and carries the change.
- [ ] A worklog record referencing that artifact commit's ≥ 7-char hash was
      appended after it (artifact commit first, then the receipt).
- [ ] Delivery records carry non-empty `evidence`; decision records carry a
      non-empty `decision`.
- [ ] No existing record was edited, reordered, or deleted.

`role: am` and docs-only commits stay unblocked when the checklist slips;
catch it at the next checkpoint instead.

## Appendix — schema v2 samples

One record per line (JSONL). Delivery record (item K68):

```json
{"date": "2026-12-06T10:32", "role_id": "engineer", "item": "K68", "summary": "Added the osp-worklog skill and switched the three consumers to the dual-read helper.", "files": ["skills/osp-workflow/osp-worklog.md", "scripts/osp_worklog.py", "scripts/osp_events.py"], "commit": "9f2c4e1", "evidence": "uv run pytest -q -> 214 passed", "session": "docs/specs/2026-12-06-worklog-skill.md", "spec": "docs/specs/2026-12-06-worklog-skill.md", "orca_session_id": "orca:run/R12/dispatch/w3", "worktree_id": "folder:9", "decision": null}
```

Decision record (no commit, non-empty `decision`):

```json
{"date": "2026-12-06T11:05", "role_id": "am", "item": "K68", "summary": "ask (within authority): legacy records stay unmigrated; dual-read only.", "files": [], "commit": "", "evidence": "", "session": "docs/adr/2026-12-06-worklog-schema-and-skill.md", "spec": "", "orca_session_id": "", "worktree_id": "", "decision": "No migration: minute precision cannot be recovered for old records."}
```
