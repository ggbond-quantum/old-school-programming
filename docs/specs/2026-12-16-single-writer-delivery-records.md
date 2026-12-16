---
id: spec-2026-12-16-single-writer-delivery-records
type: spec
work_item: K131
status: satisfied
supersedes: null
owner: am
created: 2026-12-16
---

# Spec: single-writer delivery records — one fact, one derivation

- Date: 2026-12-16
- Status: satisfied
- Work item: K131
- Size: T-medium — five focused script/doc changes, no route or skill surface change.

## Background

Delivery facts (item, commit, evidence, files) are currently hand-copied into
several places: the kanban note, the commit request, the role worklog, and
prose docs. Each hand copy is a drift opportunity. The fix makes scripts the
single writer: the commit request stays the one place a human-authored
delivery fact enters the system; the worklog record and kanban done-note are
derived automatically at post-commit; hand edits to machine-owned state are
refused; `osp-check` reports residual drift read-only.

Existing mechanisms this builds on (verified):

- `osp_hook.on_pre_tool_use` records every decision in the ledger in
  OBSERVING mode and only returns `permissionDecision` in ARMED mode.
- `osp_events._append_worklog` is the only worklog write path; dedup keys on
  summary prefixes (`worker-start: `, `worker-done: `, `merge `).
- `osp_worklog.normalize_record` drops unknown keys — a new field must be
  registered there or dedup cannot see it.
- `osp_commit_gate.post_commit` already archives the consumed request under
  `.osp/commit-history/`; the archive keeps the full files list.

## Design

### Step 2 — hook ban on hand edits (single writer)

`osp_hook.py`: a new reason code `OSP_HAND_EDIT = "OSP_STATE_HAND_EDIT"`.
In `on_pre_tool_use`, when the tool name contains `write` or `edit`
(case-insensitive; covers Write/Edit/MultiEdit/NotebookEdit) and any
`collect_paths()` path resolves (via `norm`) to `.osp/kanban.md` or
`.osp/roles/*/worklog.jsonl`, the decision is `deny` with a reason pointing
to `scripts/osp_events.py` / `scripts/osp_board.py`. Same OBSERVING/ARMED
semantics as existing bans: ledger records `would_block` in OBSERVING,
`permissionDecision` only in ARMED. The ban takes precedence over the other
checks (it is the most specific rule). Script writes bypass agent hooks and
stay allowed.

### Step 3 — validated event writes + explicit `event` field

`osp_worklog.py`: add `event` to `V2_KEYS` and to `normalize_record`
(pass-through, default `""`); old records without the field normalize to
`""` and are never rewritten.

`osp_events._append_worklog` gains an `event=""` parameter and validates
before appending; violations raise `ValueError("REFUSED: ...")`:

- `files`: at most 8 entries; each entry repo-relative (reuse the
  `_normalize_paths` rule), no commas or newlines inside an entry (blob
  strings refused);
- `commit`: when non-empty, must match `^[0-9a-f]{7,40}$`;
- `event == "worker-done"`: evidence must be non-empty;
- decision records (`decision` non-empty and not a decision marker): the
  decision text must be non-empty (already implied by the caller contract).

`apply()` catches `ValueError` and returns `(None, str(exc))` so the CLI
refusal path is unchanged. Callers pass `event=` for worker-start,
worker-done, ask (within), escalation, and merge. Summary prefixes stay for
back-compat. Dedup in `_apply_worker_start`, `_apply_worker_done`,
`_apply_merge`, and orphan detection in `recover()` matches
`record.get("event") == <name>` OR (no `event` field AND summary starts with
the legacy prefix). Validation applies to new writes only; dirty legacy
records on disk are never migrated.

### Step 1 — post-commit auto-derivation

`osp_commit_gate.post_commit`, after archiving the request: resolve
`git rev-parse HEAD`; lazily import `osp_events`; skip when
`osp_events.evidence_for_commit(root, item, hash)` already finds a record
(idempotent per item+commit); otherwise append one worklog record via
`osp_events._append_worklog` with `role=request.role`, `item=request.item`,
`summary="worker-done: " + request.message`, `files=request.files[:8]`,
`commit=hash`, `evidence=request.evidence`, `session=request.session`,
`event="worker-done"`; then `osp_events._set_note(root, item, "done",
hash[:7])` when the item is on the board.

Decisions: the worklog `files` list is capped at 8 entries — the full list
stays authoritative in the commit-history archive. The derivation runs for
every gated commit (including requirement/Spec commits); it is idempotent
per (item, commit) and the merge gate keeps passing because the auto record
carries item+commit+evidence. The whole derivation is best-effort
(try/except -> stderr warning); it never blocks the commit and never stages
files — the derived state rides the next `.osp` state batch commit.

### Step 5 — read-only delivery drift report

`osp_check.py` adds delivery drift warnings (exit code stays 0):

- worklog `commit` values must resolve in git
  (`git rev-parse --verify <prefix>^{commit}`, only when the root is a repo);
- commit-history archives (the request JSON has no hash) match a worklog
  record by `item` + `summary == "worker-done: " + message`; an unmatched
  archive is a warning (legacy noise tolerated);
- kanban `done=<hash>` notes: the hash resolves in git and a worklog record
  exists for the item;
- `worker-done` records with empty evidence are a warning.

Counts land under `result["drift"]["delivery"]`.

### Step 4 — doc closure

- `skills/osp-workflow/osp-worklog.md`: document the `event` field, the
  single-writer rule (scripts write; the hook denies hand edits), the write
  validation rules, and post-commit auto-derivation; reviewer/decision
  records go through `osp_events.py ask` — no manual JSON append.
- `skills/osp-workflow/delivery-git.md`: "Worklog timing" and the
  post-review batch step reflect that the delivery worklog record and the
  done note are auto-derived by post-commit; the state commit still batches
  them.
- `skills/osp-retrospective/references/osp-retrospective.md`: step 11's
  legacy manual-append instruction (with `commit_hash`) is replaced with
  `osp_events.py` usage.
- Audit `roles/pm/SKILL.md` ("Worklog two-commit checklist") and
  `skills/osp-workflow/protocol.md` steps 10/13 for stale manual-worklog
  wording; update only what is stale. The reviewer verdict stays once in
  the Spec `## Review` section.

## Test plan

- `tests/test_hook_errors.py` (hook dispatch tests): hand-edit deny recorded in
  OBSERVING, `permissionDecision: deny` in ARMED, reason `OSP_STATE_HAND_EDIT`,
  non-edit tools and unrelated paths unaffected.
- `tests/test_osp_events.py`: `event` field written and normalized; dedup
  works with and without the field; validation refusals (blob files, >8
  files, absolute paths, bad commit hash, worker-done without evidence).
- `tests/test_osp_worklog.py`: `event` in `V2_KEYS`/`normalize_record`,
  legacy records normalize to `event=""`.
- `tests/test_commit_gate.py`: post-commit derives one worklog record +
  done note; re-run is idempotent; derivation failure never blocks;
  files capped at 8; merge-gate evidence lookup still passes.
- `tests/test_osp_check.py`: delivery drift warnings for unresolvable
  commits, unmatched archives, orphan done notes, empty evidence; exit
  stays 0.
- Full suite green: `.venv\Scripts\python -m pytest tests/ -q`.

## Acceptance criteria

- [x] Step 2: the hook denies agent Write/Edit-family tools targeting
      `.osp/kanban.md` or `.osp/roles/*/worklog.jsonl` with
      `OSP_STATE_HAND_EDIT` (ledger in OBSERVING, deny in ARMED); hook tests
      green.
- [x] Step 3: `_append_worklog` validates files/commit/evidence and writes
      the `event` field; `osp_worklog` normalizes it; dedup and `recover`
      match new field or legacy prefix; refusal tests green.
- [x] Step 1: post-commit derives the worker-done worklog record and the
      kanban done note, idempotent per (item, commit), best-effort, files
      capped at 8 with the archive authoritative; gate tests green.
- [x] Step 5: `osp-check` reports delivery drift as warnings with counts
      under `drift.delivery`, exit code unchanged; check tests green.
- [x] Step 4: worklog contract, delivery-git timing, retrospective step 11,
      and any stale PM/protocol wording updated; no doc teaches manual
      worklog JSON append anymore.
- [x] Full pytest suite green; no legacy worklog record rewritten.

## Out of scope

- Migrating or cleaning dirty legacy worklog records (e.g. the K102 files
  blob) — history is never rewritten.
- Changing OBSERVING/ARMED semantics or arming the contract.
- Any route, dispatch, or skill-surface change.

## Review

PASS (am, 2026-12-16). All six acceptance criteria verified against the
implementation:

- Step 2: `tests/test_hook_errors.py` 24 passed — OBSERVING records
  `would_block`, ARMED returns `permissionDecision: deny` with
  `OSP_STATE_HAND_EDIT`; non-edit tools and unrelated paths unaffected.
- Step 3: `tests/test_osp_events.py` + `tests/test_osp_worklog.py` 33 passed —
  `event` normalized, dedup/recover match new field or legacy prefix,
  malformed files/commit/evidence refused with `REFUSED:`.
- Step 1: gate + merge tests 32 passed — post-commit derives one worker-done
  record + done note, idempotent per (item, commit), best-effort, files
  capped at 8 with the archive authoritative.
- Step 5: `tests/test_osp_check.py` 21 passed — delivery drift warnings under
  `drift.delivery`, exit code stays 0.
- Step 4: 12 skill/role docs carry the single-writer contract; no doc teaches
  manual worklog JSON append; `tests/test_osp_super_agent_layer.py` 12 passed.
- Full suite: `.venv\Scripts\python -m pytest tests/ -q` -> 489 passed,
  2 skipped (476.95s). No legacy worklog record rewritten.
