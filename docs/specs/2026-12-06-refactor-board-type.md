---
id: spec-2026-12-06-refactor-board-type
type: spec
work_item: K72
status: satisfied
supersedes: null
owner: r-analyst
created: 2026-12-06
severity: P1
size: T-small
size_history: none
---

# Spec: Bug — `osp_board.py` rejects the `refactor` type

- Date: 2026-12-06
- Status: satisfied (fixed 2026-12-06)
- Traces to: ADR
  [2026-12-05-refactor-as-sixth-workflow](../adr/2026-12-05-refactor-as-sixth-workflow.md);
  Refactor workflow Spec
  [2026-12-05-refactor-workflow-design.md](2026-12-05-refactor-workflow-design.md)
- Severity: P1
- Size: T-small

## Observed vs expected

- Observed: `osp_board.add(root, "refactor probe", "", "refactor")` returns
  `None` and
  `REFUSED: unknown type 'refactor' (use feature | bug | experiment | architecture | algorithm | mvp)`.
- Expected: the board accepts `--type refactor`, because `refactor` is the
  sixth user-facing type implemented by K66 and its routes create `K<n>` rows
  with that type.
- Expectation source: the refactor ADR and
  `skills/osp-refactor/routes/*.md` both record type `refactor`; the board's
  `TYPES` tuple omits it.

## Impact

The refactor route cannot create its work item through the board CLI; the AM
has to write the row by hand or use another type, which breaks the type-aware
done gate and the board's type vocabulary.

## Reproduction (RED)

```text
>>> osp_board.add(root, "refactor probe", "", "refactor")
(None, "REFUSED: unknown type 'refactor' "
       "(use feature | bug | experiment | architecture | algorithm | mvp)")
```

Captured 2026-12-06 against the working tree at the MVP change.

## Root cause

`scripts/osp_board.py` line 38 defines
`TYPES = ("feature", "bug", "experiment", "architecture", "algorithm", "mvp", "legacy")`.
K66 added the refactor type to the workflow skills but did not add it to this
tuple, and no board test asserted the full type vocabulary.

## Fix scope

- `scripts/osp_board.py`: add `"refactor"` to `TYPES`.
- `tests/test_osp_board.py`: assert that `add(..., "refactor")` succeeds and
  that the refusal message lists the seven workflow types.
- No other file changes; no new document type.

Adjacent defects are new Bug items. The MVP workflow change only added `mvp`
to `TYPES`; this Bug adds the missing `refactor` and keeps the accepted refactor
ADR's vocabulary whole.

## Regression (GREEN)

`tests/test_osp_board.py` adds a successful `refactor` add and an exact
unknown-type refusal check.

- RED (before the fix):
  `osp_board.add(root, "refactor probe", "", "refactor")` ->
  `REFUSED: unknown type 'refactor' (use feature | bug | experiment |
  architecture | algorithm | mvp)`.
- GREEN:
  `.venv/Scripts/python.exe -m pytest -q tests/test_osp_board.py` ->
  `17 passed in 19.60s`.
- Full suite: `.venv/Scripts/python.exe -m pytest -q` ->
  `286 passed, 2 skipped in 275.09s`.
- `python scripts/osp_docs_index.py rebuild` / `check` and
  `python scripts/osp_sad_check.py` -> green after this update.

## Acceptance criteria

- [x] `osp_board.add(..., "refactor")` returns a row with `type == "refactor"`.
- [x] The unknown-type refusal message lists
      `feature | bug | refactor | experiment | architecture | algorithm | mvp`.
- [x] The new board test fails before the fix and passes after it.
- [x] The full test suite, docs index check, and SAD check are green.

## Review

Independent reviewer (read-only subagent) verdict: PASS. It confirmed the diff
contains only the `TYPES` tuple and the two board tests, the tuple matches the
accepted refactor ADR, and the tests cover a successful `refactor` add and the
exact seven-type refusal message; `pytest -q tests/test_osp_board.py` -> 17
passed. Findings: Low (the refusal test initially used substring assertions,
tightened to the exact `feature | bug | refactor | ...` string) and Low (the
Spec checkboxes and status were open, closed in this update). No Blocker or
High.

## Write-back check

- [x] New architectural decision made? → No; this restores the accepted
      refactor ADR's type vocabulary.
- [x] The expectation was undocumented? → No.
- [x] Project structure changed? → No.
