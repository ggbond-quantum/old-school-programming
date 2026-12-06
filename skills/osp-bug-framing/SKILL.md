---
name: osp-bug-framing
description: 'Turn a reported defect into a confirmed Bug framing and parent Bug Spec: observed vs expected, expectation source, impact, acceptance, and severity. Not for RED reproduction, fixing, new behavior, or architecture decisions.'
---

# OSP Bug Framing

## Purpose

Turn a reported defect into a confirmed Bug framing and a parent Bug Spec. The
expected behavior already exists; framing checks the deviation and its source,
not a new product scope.

## When / When not

Use for Bug T-medium and T-large. T-small uses the compressed route and
`.osp/plan.md`.

Do not use for a new capability (`osp-feature`), a hypothesis
(`osp-experiment`), or a standalone architecture decision
(`osp-architecture`).

## Inputs

- `K<n>`, the report verbatim, and the severity.
- The PRD, SAD, change TRD, Spec, or contract that owns the expectation.
- Read-only access to the affected code.
- `templates/spec/bug-spec.md`.

## Procedure

1. Capture the six framing items:
   - observed behavior;
   - expected behavior;
   - expectation source (PRD/SAD/change TRD/Spec/contract/client
     confirmation);
   - affected modules;
   - acceptance (observed behavior gone and regression retained);
   - severity P0/P1/P2.
2. Identify the deviation source and whether the expectation is contested or
   ambiguous. If contested, invoke `osp-problem-definition` for a bounded
   exploration before writing.
3. Write the parent Bug Spec from the template. Fill Observed vs Expected,
   Impact, Acceptance, Severity, and Expectation source. Leave Reproduction,
   Root cause, Fix scope, and Regression to RED/GREEN.
4. Confirm with the client once; at most one clarification round. Record open
   questions and the size history.
5. Hand off to impact analysis for T-large or RED for T-medium.

## Outputs

- `docs/specs/<date>-<slug>.md` from `templates/spec/bug-spec.md`.
- Front-matter `parent` for a child; severity, size, and size history.
- A framing record in the worklog.

## Gates

The framing gate: all six items are complete, the expectation source is cited,
severity is set, and the client confirms once. No reproduction is required at
this gate.

## Failure and stop rules

- A missing expectation source is an open question, not a Bug.
- A new capability is a Feature child.
- A non-deterministic signature is not rejected here; it is recorded for the
  Experiment child rule.

## Done and evidence

Show the parent Spec path, six items, expectation source, severity, client
confirmation, and open questions.

## Boundaries

- No RED, fix, new behavior, architecture decision, or scope expansion.
- No Handoff section; routing belongs to the role preflight and
  `.osp/capabilities.md`.
