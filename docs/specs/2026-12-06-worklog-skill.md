---
id: spec-2026-12-06-worklog-skill
type: spec
work_item: K68
status: draft
supersedes: null
owner: architect
created: 2026-12-06
---

# Spec: osp-worklog skill — schema v2, dual-read compatibility, write discipline

- Date: 2026-12-06
- Status: draft
- traces_to: PRD `docs/prd/index.md` (optional, T-medium)
- Tech refs: SAD `docs/sad/08_crosscutting_concepts.md` + ADR [2026-12-06-worklog-schema-and-skill](../adr/2026-12-06-worklog-schema-and-skill.md) + ADR [2026-12-05-worklog-first-injection](../adr/2026-12-05-worklog-first-injection.md)

## Background

The worklog contract is split across docs/README, osp_events.py, and the K65
injection ADR, with three record generations on disk. This spec implements the
ADR: a dedicated `osp-worklog` skill, schema v2, dual-read consumers, and the
advisory write discipline. Scope excludes rotation, query tooling, and any
mechanical gate.

## Acceptance criteria

- [x] `skills/osp-worklog/SKILL.md` exists with four duties + appendix: (a) the
      schema-v2 field table (all 12 fields with the ADR's rules, verbatim
      semantics); (b) write discipline — who writes when (artifact commit then
      record referencing its ≥7-char hash, reviewer conclusions, AM state
      changes), the three-way rule (summary ≤3 sentences = what / evidence =
      command+result / files ≤8 repo-relative paths), decision records marked
      by a non-empty `decision`; (c) consumption contract naming the three
      sanctioned consumers (injection selectors via osp_brief, weekly metrics,
      evidence_for_commit) and the never-rewrite rule for legacy records;
      (d) the `role: am` two-commit checklist; (e) appendix with one delivery
      and one decision record sample in schema v2.
- [x] Schema v2 writer: `scripts/osp_events.py` `_append_worklog` emits the v2
      field set (`date` minute-stamp `YYYY-MM-DDTHH:MM`, `role_id` derived from
      the file path, `commit` instead of `commit_hash`, `orca_session_id`
      instead of `session_ref`, `spec` and `worktree_id` parameters), and
      machine fields (`role_id`, `orca_session_id`, `worktree_id`) are
      auto-filled — no manual entry path.
- [x] Dual-read helper (e.g. `scripts/osp_worklog.py` or a function in
      osp_events.py) resolves old/new key pairs (`commit`/`commit_hash`,
      `orca_session_id`/`session_ref`) and date-only vs minute-stamp `date`;
      `evidence_for_commit()`, `osp_brief.py` worklog tail/injection, and
      `osp_metrics.py` date filtering all go through it; legacy `run_id`
      records parse without error. Existing `.osp/roles/*/worklog.jsonl` files
      are byte-identical after the change (no rewrite).
- [x] K65 injection continuity: a manifest selecting records renders v2 records
      unchanged (summary ≤400, evidence included, files ≤8 with "+N more");
      `match`/`items` selectors still work against `item` and the renamed
      fields; tail rendering of legacy records unchanged.
- [x] `uv run pytest -q` passes with new/updated tests covering: v2 record
      written by a simulated dispatch event; dual-read of a synthetic legacy
      record (`run_id`, `commit_hash`, date-only); `evidence_for_commit()`
      matching a v2 record by `item` + `commit` prefix.
- [x] `docs/README.md` worklog section rewritten to the v2 schema summary +
      link to `skills/osp-worklog/SKILL.md`; `session_ref` mentions swept from
      skills/ and docs/ (grep for `session_ref` returns only the dual-read
      helper and changelog/history contexts).

## Write-back check

- [x] New architectural decision made? → this ADR; flip to accepted on approval
- [x] Architecture changed? → update SAD 08 (crosscutting: worklog record
      contract) and the decision log row
- [x] Non-trivial technical requirements? → quick TRD if the dual-read helper
      touches more than the three named consumers
- [x] Project structure changed? → refresh the digest: `python scripts/osp_init.py`
