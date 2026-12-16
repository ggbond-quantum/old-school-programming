# OSP TDD — the Build Test Contract

The red → green loop belongs to `osp-build`; this reference makes it produce
tests worth keeping. Read `docs/CONTEXT.md` so test names match the domain
language; respect area ADRs.

## What a good test is

Tests verify behavior through public interfaces, not implementation details:
a good test reads like a specification ("user can checkout with valid cart")
and survives refactors.

## Seams: where tests go

A **seam** is the public boundary where you observe behavior without reaching
inside. Tests live at seams, never against internals.

**Test only at pre-agreed seams**: write down the seams under test and confirm
them with the client before any test; effort lands on critical paths and
complex logic, not every edge case.

When the interface shape is in question, `osp-codebase-design` supplies the
vocabulary (module, interface, depth, seam, adapter, leverage, locality) — a
reference, not a session to run.

## Anti-patterns

- **Implementation-coupled**: mocks internal collaborators, tests private
  methods, or verifies through a side channel (database instead of interface).
  Tell: breaks on a refactor without behavior change.
- **Tautological**: the assertion recomputes the expected value the way the
  code does (`expect(add(a, b)).toBe(a + b)`, a hand-derived snapshot), passing
  by construction. Expected values come from an independent source: a
  known-good literal, a worked example, the Spec.
- **Horizontal slicing**: all tests first, then all implementation — bulk
  tests verify imagined behavior. Work in **vertical slices**: one test → one
  implementation → repeat, each test a **tracer bullet** responding to the
  last cycle.

## Boundaries

- No tests at unconfirmed seams or against internals.

## Done and evidence

- Seam list confirmed; every tested behavior has red output and a green run;
  no implementation-coupled, tautological, or horizontal-slice tests.
- Evidence: seam list, red output, green counts, criterion map.