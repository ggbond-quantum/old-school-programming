---
id: spec-2026-12-06-refactor-board-type
type: spec
work_item: K72
status: draft
supersedes: null
owner: r-analyst
created: 2026-12-06
severity: P1
size: T-small
size_history: none
---

# Spec: Bug — `osp_board.py` rejects the `refactor` type

- Date: 2026-12-06
- Status: draft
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

Adjacent defects are new Bug items. The MVP workflow change only adds `mvp` to
`TYPES`; it does not fix this omission.

## Regression (GREEN)

A new board test adds a `refactor` row and asserts the type; the full suite
stays green.

## Acceptance criteria

- [ ] `osp_board.add(..., "refactor")` returns a row with `type == "refactor"`.
- [ ] The unknown-type refusal message lists
      `feature | bug | refactor | experiment | architecture | algorithm | mvp`.
- [ ] The new board test fails before the fix and passes after it.
- [ ] The full test suite, docs index check, and SAD check are green.

## Review

<Reviewer verdict after the fix: RED failed before, GREEN passes, and the diff
contains only the tuple and the board test.>

## Write-back check

- [ ] New architectural decision made? → No; this restores the accepted
      refactor ADR's type vocabulary.
- [ ] The expectation was undocumented? → No.
- [ ] Project structure changed? → No.
