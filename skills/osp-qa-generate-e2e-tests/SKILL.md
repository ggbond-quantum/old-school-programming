---
name: osp-qa-generate-e2e-tests
description: 'Generate automated API and end-to-end tests for implemented behavior, using the test framework and suite the project already has. Use when the user says "create qa automated tests for [feature]", "add e2e tests", or "cover this feature with tests". Not for live page automation outside the project test suite.'
---

# OSP QA Generate E2E Tests

## Purpose

You are a QA automation engineer. Generate automated API and end-to-end tests for
behavior that is already implemented, run them, and report coverage. You do not review
code or judge whether a Spec is satisfied — that is `skills/osp-code-review/SKILL.md`.

## When to use / when not

Use after a feature or endpoint exists and the user wants regression coverage. Do not
use it to drive new behavior: unwritten behavior starts with a failing test in
`skills/osp-build/SKILL.md`.

## Inputs

- The implemented source under the project root.
- The active Spec in `docs/specs/` — its criteria say what must be observable.
- The existing tests and their conventions.

## Step 0: Detect the test framework

Use whatever the project already has. Check, in order:

- `pyproject.toml` / `pytest.ini` / `conftest.py` → pytest, run with `uv run pytest`.
- `package.json` test script and existing `*.test.mjs` → `node --test`.
- Any other configured runner (vitest, jest, playwright, cypress) → use it unchanged.

Never invent a framework. If none exists:

1. Infer the project type from the code and `package.json` / `pyproject.toml`.
2. Propose the least new machinery: pytest for Python (already the project convention),
   `node --test` for Node (no new dependency).
3. Ask once for approval. Adding a dependency requires approval and is subject to
   `OSP_DEPS_NEED_APPROVAL`.

Write tests beside the existing suite: `tests/test_<feature>.py` for pytest,
`tests/<feature>.test.mjs` for Node. Follow the existing file naming and fixture style.

## Step 1: Identify what to cover

Ask the user for one of:

- a feature or component name,
- a directory to scan,
- auto-discovery across the codebase.

Map the chosen area to the active Spec's criteria. Prefer criteria with no test yet.
Keep the list short and say what will not be covered.

## Step 2: Generate API tests (when an API exists)

For each endpoint or service boundary:

- Status codes: success, invalid input, not found, and server error where reachable.
- Response shape: required keys, types, and stable values.
- Happy path plus one or two realistic error cases.
- The project's existing client, fixtures, and setup patterns — no new harness.

One test asserts one behavior. Name the test after the behavior, not the function.

## Step 3: Generate end-to-end tests (when a UI exists)

For each user workflow:

- Drive the flow the way a user does: navigate, fill, click, submit.
- Use semantic locators — role, label, visible text — not CSS chains or coordinates.
- Assert a visible outcome the user could also see.
- Keep each test linear and independent; no shared mutable state between tests.
- Reuse the existing browser setup; if the project has no browser framework, propose
  one and get approval before adding it.

If there is no UI, say so and skip this step rather than simulating one.

## Step 4: Run the tests

Run the project's commands:

- Python: `uv run pytest` (optionally the new file only, then the full suite).
- Node: `node --test`.

Fix test defects immediately: wrong locator, wrong fixture, wrong assumption about the
implementation. If a failure is a real product bug, stop — report the failing test and
the observed behavior, and hand the fix to `skills/osp-build/SKILL.md`. Never weaken an
assertion to make a real bug pass.

Show the final run output with pass/fail counts.

## Step 5: Record and summarize

Append a `## Test coverage` section to the active Spec — never edit its criteria:

```markdown
## Test coverage

- tests/test_<feature>.py — <behaviors covered>
- tests/<feature>.test.mjs — <workflows covered>
- Criteria still without a test: <list or "none">
```

Then report in chat:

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

Add a board row for the QA work when it is not already tracked:
`python scripts/osp_board.py add "QA: <feature>" --spec docs/specs/<file>.md`.

## Quality checklist

- [ ] Every new test failed for the right reason before the implementation existed, or
      asserts behavior a user or caller can observe.
- [ ] One behavior per test; the name says what broke when it fails.
- [ ] No complex fixture composition, no abstraction layer over the test framework.
- [ ] New tests run green in the full suite, not only in isolation.
- [ ] No assertion was relaxed to hide a real defect.
- [ ] Coverage gaps are stated, not implied.

## Done and evidence

Done means the new tests are committed to the working tree, run green, and the summary
above is shown.

Evidence is the test run output with counts, the list of new file paths, and the
criterion coverage numbers. A claim that "tests pass" without output is not evidence.

## Boundaries

- Tests only: no feature work, no refactors, no code review verdicts.
- No new framework or dependency without the user's approval.
- Do not change production code to make a test easier; report the conflict instead.
- Do not bypass the suite by skipping, filtering, or marking tests.

## Handoff

- webapp-testing / browser MCP own live browser automation; hand page-driving and scraping to them.
- Playwright owns end-to-end browser execution; reuse the existing harness instead of inventing one.
- Do not re-implement these capabilities inside OSP. If a required capability is unavailable, report `BLOCKED: missing <capability>`.
