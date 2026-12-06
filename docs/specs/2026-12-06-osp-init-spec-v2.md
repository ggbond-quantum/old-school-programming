---
id: spec-2026-12-06-osp-init-spec-v2
type: spec
work_item: K73
status: satisfied
supersedes: null
owner: engineer
created: 2026-12-06
---

# Spec: osp-init v2 — integrity checker, safe paths, never-fail degradation

- Date: 2026-12-06
- Status: satisfied
- traces_to: none (T-small)
- Tech refs: SAD `docs/sad/05_building_block_view.md` + ADR
  [2026-12-06-osp-init-spec-v2](../adr/2026-12-06-osp-init-spec-v2.md)

## Background

`osp-init` is the entry point for empty and unfamiliar projects. This Spec pins
the v2 contract: a read-only checker, honest degradation, safe path handling, a
fixed output skeleton, a state-based handoff, and a `Never` boundary.

## Acceptance criteria

- [x] `scripts/osp_check.py` exists, imports only the standard library, never
      writes or deletes, supports `--root` and `--json`, and returns 0/1/2 per
      the contract; `tests/test_osp_check.py` covers all three exits plus an
      internal exception mapped to 2 without a traceback.
- [x] Required set: `contract.json`, `state.md`, `ledger.jsonl`, `kanban.md`,
      `capabilities.md`, `context/architecture.md`, `context/receipt.json`.
      Conditional: `context/git-summary.md` only when git has at least one
      commit; `config.json` / `install.json` parsed when present but never
      required. Out of scope: `.trae/hooks.json`, `roles/`, `plan.md`, `docs/`.
      Missing required returns 1; a fresh `git init` with zero commits returns 0
      with a warning.
- [x] Depth: L1 existence + L2 parse (`utf-8-sig`) + L3 minimal schema are
      failures (2); L4 drift (receipt age, git commit delta, directory count
      change) is advisory only. Minimal schema covers: contract `mode` in
      {OBSERVING, ARMED}; state six labelled rows with an integer Steps; kanban
      header with the board columns; receipt with generator/timestamp/
      files_scanned/dirs/dependency_analysis; architecture with a mermaid fenced
      block; capabilities with a table header; ledger lines as JSON. A trailing
      partial ledger line is a warning, not a failure.
- [x] Encoding: JSON plus `state.md` / `kanban.md` are read with `utf-8-sig`;
      decode or schema failure returns 2. `architecture.md` / `capabilities.md` /
      `git-summary.md` that are not UTF-8 are warnings. The checker never
      rewrites a file; a BOM-prefixed valid JSON is accepted.
- [x] Unsafe path: an `.osp` that is a symlink or a regular file makes the
      checker return 2; init refuses to write, exits 1, and deletes nothing.
- [x] `SKILL.md` prescribes the payload order: `.osp/install.json`
      `osp_root/scripts/osp_init.py` → project-local `scripts/` → the
      skill-relative `../../scripts/` → stop with a clear message. A text test
      pins the order and the stop rule; the agent performs the resolution, so no
      code helper is required.
- [x] Root selection: no git → cwd; inside git with cwd ≠ top level → ask once
      (repository root or current subdirectory); never silently choose the top
      level. The rule is stated in `SKILL.md`; any helper added for it is tested.
- [x] Malformed or BOM `contract.json`: no traceback, exit 0, file bytes
      unchanged, output says "contract unreadable, left untouched, mode
      unverified"; the checker returns 2 for invalid JSON or schema.
- [x] No git: stdout does not claim a `git-summary.md` write; it reports history
      skipped. A zero-directory, zero-file project is reported as empty, and the
      receipt's next action does not suggest TopoCodology.
- [x] Write failure: a partial write failure exits 0 with written / failed /
      next-action lists; an `.osp` that cannot be created or written at all
      exits 1; no rollback.
- [x] `skills/osp-init/SKILL.md` has six sections: Trigger / Preflight /
      Procedure / Output contract / Handoff / Never. The output skeleton has
      seven labelled fields (scenario, written, preserved, skipped, structure,
      boundary and check, next), rendered in the user's language. `Never`
      contains the six rules; `/osp-arm` is not recommended; handoff is
      state-based.
- [x] Text assertions pin the six sections, the Never list, the seven output
      fields, and the absence of `/osp-arm`.
- [x] Behaviour tests cover empty/no-git, corrupt contract, BOM, install-only
      partial `.osp`, refresh preservation, ledger half-line, symlink refusal,
      write failures, non-UTF-8 warnings, drift, and a fresh git repository with
      zero commits; text tests pin the payload order.
- [x] SAD 05 adds the `osp_check.py` row; `scripts/osp_sad_check.py` passes; the
      docs index is rebuilt; the plugin payload is rebuilt with
      `python scripts/osp_package.py` (never hand-edited; no live install);
      `uv run pytest -q` passes; `python scripts/osp_init.py` runs on this repo
      with no false claims.

## Write-back check

- [x] New architectural decision made? → ADR
      [2026-12-06-osp-init-spec-v2](../adr/2026-12-06-osp-init-spec-v2.md)
      (proposed; flip to accepted on approval)
- [x] Architecture changed? → SAD 05 building block view adds `osp_check.py`;
      the decision log is updated
- [x] Non-trivial technical requirements? → no TRD (T-small; the impact fits
      this Spec)
- [x] Project structure changed? → refresh the digest with
      `python scripts/osp_init.py`
