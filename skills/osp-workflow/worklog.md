# OSP worklog and docs index (shared contract)

> Shared contract, not a skill: worklog schema, script-only writers, docs
> index rebuild. Dispatch mechanics: `../osp-dispatch/SKILL.md`.

## Worklog (script-only)

`.osp/roles/<role>/worklog.jsonl` is written only by `scripts/osp_events.py`
(one writer; hand edits refused). Delivery `worker_done` records are derived
by `scripts/osp_commit_gate.py post-commit` from the approved request (the
producer is its `author`); decision records (`ask`, `escalation`, `recover`)
go through `osp_events.py`. Records are never rewritten; corrections append.
The CLI validates every field; the schema below is the reference.

### Schema (v2)

| Field | Rule |
|---|---|
| `schema` | `2` |
| `ts` | UTC ISO-8601 |
| `item` | `K<n>` on the board |
| `role` | existing role id (`.osp/roles/<id>/` or `roles/<id>/`) |
| `event` | `worker_start`, `worker_done`, `ask`, `escalation`, `recover` |
| `summary` | required, one line |
| `session` | primary-document path |
| `run`, `dispatch`, `orca_session_id` | required for worker events |
| `files` | <=8 single-path entries |
| `commit` | 7-40 hex chars (`worker_done`) |
| `evidence` | required for `worker_done` |
| `question`, `authority`, `answer`, `options` | required for `ask` |

Legacy v1 records stay readable via `scripts/osp_worklog.py` (normalization
only); `osp_brief.py` consumes the last five normalized records or a
manifest-selected window.

Worker-start sample:

```json
{"schema":2,"ts":"2026-08-01T10:00:00Z","item":"K12","role":"engineer","event":"worker_start","summary":"Implement the cache","session":"docs/specs/K12.md","run":"run_1","dispatch":"dispatch_1","orca_session_id":"term_1"}
```

Worker-done sample:

```json
{"schema":2,"ts":"2026-08-01T10:20:00Z","item":"K12","role":"engineer","event":"worker_done","summary":"Cache implemented","session":"docs/specs/K12.md","run":"run_1","dispatch":"dispatch_1","orca_session_id":"term_1","files":["src/cache.py","tests/test_cache.py"],"commit":"abc1234","evidence":"python -m pytest tests/test_cache.py -q => 1 passed"}
```

## Worklog two-commit checklist (advisory)

Run before every lead handoff and at checkpoints:

- [ ] A worklog line exists for each completed stage; delivery lines are
  gate-derived, decision lines went through `osp_events.py`
- [ ] `python scripts/osp_docs_index.py check` passes (no drift); rebuild only
  through `osp_events.py merge` or a script-driven docs change
- [ ] Board notes match the worklog commits and the docs index covers touched
  documents

Router state (`chore(state):`) and docs-only commits stay unblocked when the
checklist slips; only content commits wait for it. Not a script-enforced
gate; the watchdog still fails closed on gate failures.

## Docs index

`scripts/osp_docs_index.py rebuild` scans
`docs/{prd,trd,specs,adr,algorithms,plans,sad,meetings}` into
`.osp/docs/index.jsonl`; the router runs `check` at checkpoints and the worker
lead refreshes through `osp_events.py merge` after every merge.