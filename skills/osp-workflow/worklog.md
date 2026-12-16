# OSP Worklog (shared contract)

The worklog is a role's receipt book: `.osp/roles/<id>/worklog.jsonl`,
append-only JSON Lines, one record per performed unit of work. This contract
page owns the schema, write discipline, and consumption.
Writers, the injection system, and the weekly report quote this page.
`commit` replaces the older `commit_hash`; `orca_session_id` replaces
`session_ref` (ADR [2026-12-06](../../docs/adr/2026-12-06-worklog-schema-and-skill.md)).

## 1. Schema v2

Every record carries exactly these fields:

| Field | Req | Rule |
|---|---|---|
| `date` | yes | ISO 8601 local time to the minute, `YYYY-MM-DDTHH:MM` (e.g. `2026-12-06T10:32`), no timezone suffix |
| `role_id` | yes | derived by the writer from the file path *(machine auto-filled — never hand-fill)* |
| `item` | yes | kanban row id; `ad-hoc` when none |
| `summary` | yes | ≤ 3 sentences, what was produced only |
| `files` | yes | repo-relative paths, ≤ 8 entries; one path per entry (no comma/newline blobs) |
| `commit` | delivery | artifact commit, 7–40 hex characters (renamed from `commit_hash`) |
| `evidence` | delivery | test command + result; required for `worker-done` |
| `session` | no | referenced primary document path (Spec/PRD/ADR/Note) |
| `spec` | no | acceptance document path; may equal `session` |
| `orca_session_id` | no | Orca session id (replaces `session_ref`) *(machine auto-filled — never hand-fill)* |
| `worktree_id` | no | `<repoId>::<path>` or `folder:<id>` *(machine auto-filled — never hand-fill)* |
| `decision` | no | decision records only; a non-empty `decision` marks a decision record |
| `event` | no | the `osp_events.py` event name (`worker-start`/`worker-done`/`ask`/`escalation`/`merge`); legacy records normalize to `""` *(machine auto-filled — never hand-fill)* |

The writer (`scripts/osp_events.py _append_worklog`) fills the machine fields
(`role_id`, `orca_session_id`, `worktree_id`, `event`) from the file path and
the dispatch context; there is no manual entry path for them. It validates
delivery facts before appending (files shape and count, hex commit, non-empty
`worker-done` evidence, non-empty decision) and refuses violations with
`REFUSED:`.

## 2. Write discipline (single writer)

Scripts are the only worklog writers. The OSP hook denies agent Write/Edit
tools targeting `.osp/roles/*/worklog.jsonl` or `.osp/kanban.md`
(`OSP_STATE_HAND_EDIT`: recorded in OBSERVING, blocked in ARMED). Never append
JSON lines by hand.

- **Delivery records are derived, not typed.** The commit request
  (`.osp/commit-request.json`) is the one place delivery facts are authored;
  `osp_commit_gate.py` post-commit derives one `worker-done` worklog record
  (item, message, files capped at 8, commit hash, evidence) and the kanban
  `done=<hash>` note, idempotent per (item, commit). The commit-history
  archive keeps the full files list.
- **Reviewer conclusions** are recorded per `skills/osp-workflow/review.md`
  through `osp_events.py ask` (verdict and scope in the worklog, gate
  artifacts in the commit request) — no manual JSON append.
- **Route-lead state changes** (dispatch, escalation, merge, acceptance) are
  recorded as decision records through `osp_events.py`
  (`worker-start`/`ask`/`escalation`/`merge`).

The three-way rule: `summary` = what was produced (≤ 3 sentences, no process
narration), `evidence` = the proof (the real command and its result), `files` =
where it landed (repo-relative, ≤ 8 paths). A record without `commit` and
`evidence` is a decision note: it carries a non-empty `decision` instead. There
is no `type` enum — the empty-vs-set `decision` field is the only marker.

## 3. Consumption contract

Records are history, not config. Exactly four sanctioned consumers exist:

1. **K65 injection selectors** via `scripts/osp_brief.py`
   (`.osp/context/manifests/<role>.json` with `tail`/`items`/`match`).
2. **Weekly metrics** via `scripts/osp_metrics.py` (worklog entry counts by date
   window).
3. **`evidence_for_commit()`** in `scripts/osp_events.py` — the commit-gate
   proof that matches a record by `item` + `commit` prefix.
4. **Delivery drift report** in `scripts/osp_check.py` — read-only warnings
   when worklog commits do not resolve in git, commit-history archives lack a
   matching worklog record, kanban `done=` notes are orphaned, or a
   `worker-done` record has empty evidence (counts under `drift.delivery`).

Never rewrite a worklog: records are append-only history. Legacy generations
(the `run_id` era and the nine-field `session_ref` era) are read through one
dual-read helper, `scripts/osp_worklog.py`, which resolves `commit`/`commit_hash`,
`orca_session_id`/`session_ref`, and date-only vs minute-stamp `date`. Legacy
records are never migrated, backfilled, or reformatted — old lines stay
byte-for-byte as written.

### Worklog two-commit checklist (advisory)

No mechanical gate blocks a commit on a missing worklog record — the commit
gate already proves the evidence link. Delivery worklog records and kanban
`done=` notes are auto-derived by the commit gate's post-commit hook; never
append them by hand. The route lead self-checks at each checkpoint:

- [ ] The artifact commit exists and carries the change.
- [ ] The post-commit derivation produced a `worker-done` worklog record
      citing that commit's hash (`osp-check` reports delivery drift if in
      doubt).
- [ ] Delivery records carry non-empty `evidence`; decision records carry a
      non-empty `decision` (the writer enforces both).
- [ ] No existing record was edited, reordered, or deleted.

AM state commits (`chore(state):`) and docs-only commits stay unblocked when
the checklist slips; catch it at the next checkpoint instead. The router's
self-check references this checklist from the router duties in `dispatch.md`.

## Appendix — schema v2 samples

Delivery record (item K68):

```json
{"date": "2026-12-06T10:32", "role_id": "engineer", "item": "K68", "summary": "Added the osp-worklog skill and switched the three consumers to the dual-read helper.", "files": ["skills/osp-workflow/osp-worklog.md", "scripts/osp_worklog.py", "scripts/osp_events.py"], "commit": "9f2c4e1", "evidence": "uv run pytest -q -> 214 passed", "session": "docs/specs/2026-12-06-worklog-skill.md", "spec": "docs/specs/2026-12-06-worklog-skill.md", "orca_session_id": "orca:run/R12/dispatch/w3", "worktree_id": "folder:9", "decision": null, "event": "worker-done"}
```

Decision record (no commit, non-empty `decision`):

```json
{"date": "2026-12-06T11:05", "role_id": "am", "item": "K68", "summary": "ask (within authority): legacy records stay unmigrated; dual-read only.", "files": [], "commit": "", "evidence": "", "session": "docs/adr/2026-12-06-worklog-schema-and-skill.md", "spec": "", "orca_session_id": "", "worktree_id": "", "decision": "No migration: minute precision cannot be recovered for old records.", "event": "ask"}
```
