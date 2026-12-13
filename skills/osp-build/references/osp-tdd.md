# OSP TDD — the Build Test Contract

TDD is the red → green loop at the core of `osp-build`, and this reference makes
the loop produce tests worth keeping: what a good test is, where tests go, and
the anti-patterns. `references/osp-build.md` owns the step procedure and the
loop rules; every section here applies on every cycle, so consult it before and
during the loop, not after.

When exploring the codebase, read `docs/CONTEXT.md` if it exists so test names
and interface vocabulary match the project's domain language, and respect the
ADRs in the area you are touching.

## What a good test is

Tests verify behavior through public interfaces, not implementation details.
Code can change entirely; tests should not. A good test reads like a
specification: "user can checkout with valid cart" tells you exactly what
capability exists, and it survives refactors because it does not care about
internal structure.

## Seams: where tests go

A **seam** is the public boundary you test at: the interface where you observe
behavior without reaching inside. Tests live at seams, never against internals.

**Test only at pre-agreed seams.** Before writing any test, write down the seams
under test and confirm them with the client. No test is written at an
unconfirmed seam. You cannot test everything, so agreeing the seams up front is
how testing effort lands on critical paths and complex logic instead of every
edge case.

Ask: "What is the public interface, and which seams should we test?"

When the shape of that interface is itself in question, call
`osp-codebase-design` for the vocabulary: module, interface, depth, seam,
adapter, leverage, locality. It is a reference, not a session to run.

## Anti-patterns

- **Implementation-coupled**: mocks internal collaborators, tests private
  methods, or verifies through a side channel (querying the database instead of
  using the interface). The tell: the test breaks when you refactor but behavior
  has not changed.
- **Tautological**: the assertion recomputes the expected value the way the code
  does (`expect(add(a, b)).toBe(a + b)`, a hand-derived snapshot, a constant
  asserted equal to itself), so it passes by construction and can never disagree
  with the code. Expected values must come from an independent source of truth: a
  known-good literal, a worked example, the Spec.
- **Horizontal slicing**: writing all tests first, then all implementation. Bulk
  tests verify imagined behavior; work in **vertical slices** instead: one test
  → one implementation → repeat, each test a **tracer bullet** that responds to
  what the last cycle taught you.

## Boundaries

- No tests at unconfirmed seams or against internals.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.

## Done and evidence

- The seam list is confirmed.
- Every tested behavior has a red output and a green run.
- No implementation-coupled, tautological, or horizontal-slice tests.
- Evidence: the seam list, red output, green counts, and the criterion map.
