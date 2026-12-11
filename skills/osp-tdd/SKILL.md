---
name: osp-tdd
description: '[Testing & quality] Test-driven development reference and automated test generation: red, green, one vertical slice at a time, tests at pre-agreed public seams; generate API and end-to-end tests for implemented behavior using the project''s existing framework. Use when implementing test-first, reviewing whether a test is worth keeping, or adding e2e tests. Not for refactoring, architecture design, or test-after verification.'
---

# OSP TDD

## Overview

TDD is the red → green loop, and this skill is the reference that makes the
loop produce tests worth keeping: what a good test is, where tests go, the
anti-patterns, and the rules of the loop. Every section applies on every cycle;
consult them before and during the loop, not after.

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

## Rules of the loop

- **Red before green.** Write the failing test first, then only enough code to
  pass it. Do not anticipate future tests or add speculative features.
- **One slice at a time.** One seam, one test, one minimal implementation per
  cycle.
- **Refactoring is not part of the loop.** It belongs to the review stage, not
  the red → green implementation cycle.
- **Show the red output.** A criterion stays open until the failing test and the
  passing run are both shown.

## Boundaries

- No tests after the fact disguised as TDD; the failing test comes first.
- No tests at unconfirmed seams or against internals.
- No refactoring in the red-green loop.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.

## Done and evidence

- The seam list is confirmed.
- Every tested behavior has a red output and a green run.
- No implementation-coupled, tautological, or horizontal-slice tests.
- The full suite runs at the end; skipped or filtered tests do not count.
- Evidence: the seam list, red output, green counts, and the criterion map.

## Merged references (K103)

| Mode | Reference | Absorbed from |
|---|---|---|
| qa-generate-e2e-tests | `references/osp-qa-generate-e2e-tests.md` | `osp-qa-generate-e2e-tests` |
