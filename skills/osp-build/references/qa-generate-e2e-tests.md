# OSP QA Generate E2E Tests

## Purpose

QA automation: generate API and end-to-end tests for implemented behavior,
run them, report coverage. Review and Spec verdicts belong to
`skills/osp-code-review/SKILL.md`.

## When to use / when not

After a feature or endpoint exists and the user wants regression coverage.
Unwritten behavior starts with a failing test in `skills/osp-build/SKILL.md`.

## Inputs

The implemented source; the active Spec in `docs/specs/` (its criteria say
what must be observable); the existing tests and their conventions.

## Step 0: Detect the test framework

Use what the project has: `pyproject.toml` / `pytest.ini` / `conftest.py` →
pytest (`uv run pytest`); `package.json` test script and `*.test.mjs` →
`node --test`; any other configured runner unchanged.

Never invent a framework. If none exists, propose the least new machinery
(pytest for Python, `node --test` for Node) and ask once; a new dependency
requires approval (`OSP_DEPS_NEED_APPROVAL`).

Write tests beside the existing suite (`tests/test_<feature>.py` or
`tests/<feature>.test.mjs`), following its naming and fixture style.

## Step 1: Identify what to cover

Ask for a feature name, directory to scan, or auto-discovery. Map to the
Spec's criteria, preferring untested ones; keep the list short and state what
is not covered.

## Step 2: Generate API tests (when an API exists)

Per endpoint: status codes (success, invalid input, not found, server error),
response shape (keys, types, stable values), happy path, one or two realistic
error cases. Reuse the project's client, fixtures, and setup — no new
harness. One test, one behavior; name it after the behavior, not the function.

## Step 3: Generate end-to-end tests (when a UI exists)

Drive each workflow as a user does; semantic locators (role, label, visible
text), not CSS chains or coordinates; assert a visible outcome; linear,
independent tests, no shared mutable state; reuse the browser setup (propose
one for approval if none). No UI: say so and skip.

## Step 4: Run the tests

Run the project's commands. Fix test defects (locator, fixture, assumption)
immediately. A real product bug: stop, report the failing test and observed
behavior, hand the fix to `skills/osp-build/SKILL.md`; never weaken an
assertion to make a bug pass. Show the final output with pass/fail counts.

## Step 5: Record and summarize

Append `## Test coverage` to the active Spec — never edit its criteria:

```markdown
## Test coverage

- tests/test_<feature>.py — <behaviors covered>
- tests/<feature>.test.mjs — <workflows covered>
- Criteria still without a test: <list or "none">
```

Report in chat:

```markdown
# Test automation summary

## Generated
- tests/... — <what it proves>

## Coverage
- API endpoints: <n>/<total>
- UI workflows: <n>/<total>
- Spec criteria covered: <n>/<total>

## Not covered
- <gap and why>

## Next
- <one recommended next step>
```

Add a board row `QA: <feature>` with the Spec path when untracked.

## Quality checklist

- [ ] One behavior per test; the name says what broke when it fails.
- [ ] No complex fixtures, no abstraction over the framework.
- [ ] New tests green in the full suite, not only in isolation.
- [ ] No assertion relaxed to hide a defect.
- [ ] Coverage gaps stated, not implied.

## Done and evidence

New tests in the working tree, green, summary shown. Evidence: run output
with counts, new file paths, criterion coverage numbers. "Tests pass" without
output is not evidence.

## Boundaries

- Tests only: no feature work, refactors, or review verdicts.
- No production-code changes to ease a test; report the conflict.
- No skipping, filtering, or marking tests to bypass the suite.