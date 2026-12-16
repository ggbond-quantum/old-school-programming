---
name: osp-bug-framing
description: '[Testing & quality] Frame a reported defect into a confirmed Bug Spec: observed vs expected, expectation source, impact, acceptance, and severity. Not for reproduction, fixing, or new behavior.'
---

# OSP Bug Framing

Turn a reported defect into a confirmed Bug framing and a parent Bug Spec.

## Trigger

- Frame a reported defect into a confirmed Bug Spec: observed vs expected, expectation source, impact, acceptance, and severity
- Not for reproduction, fixing, or new behavior.

## Procedure

1. Use for Bug T-medium and T-large; T-small uses the compressed route and `.osp/plan.md`. Do not use for a new capability (`osp-feature`) or a hypothesis (`osp-experiment`).
2. Inputs: `K<n>`, the report verbatim, and the severity; the PRD, SAD, change TRD, Spec, or contract that owns the expectation; read-only access to the affected code; `templates/spec/bug-spec.md`. The expected behavior already exists; framing checks the deviation and its source, not a new product scope.
3. Capture the six framing items: observed behavior; expected behavior; expectation source (PRD/SAD/change TRD/Spec/contract/client confirmation); affected modules; acceptance (observed behavior gone and regression retained); severity P0/P1/P2.
4. Identify the deviation source and whether the expectation is contested or ambiguous. If contested, invoke `osp-problem-definition` for a bounded exploration before writing.
5. Write the parent Bug Spec from the template. Fill Observed vs Expected, Impact, Acceptance, Severity, and Expectation source. Leave Reproduction, Root cause, Fix scope, and Regression to RED/GREEN.
6. Confirm with the client once; at most one clarification round. Record open questions and the size history. Hand off to impact analysis for T-large or RED for T-medium.
7. Outputs: `docs/specs/<date>-<slug>.md` from `templates/spec/bug-spec.md`; front-matter `parent` for a child; severity, size, and size history; a framing record in the worklog.
8. The framing gate requires all six items complete, the expectation source cited, severity set, and one client confirmation. No reproduction is required at this gate. Show the parent Spec path, six items, expectation source, severity, client confirmation, and open questions.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Framing gate: all six framing items complete, expectation source cited, severity set, and client confirmation once; no reproduction required at this gate.
- Evidence: the parent Spec, six items, expectation source, severity, client confirmation, and open questions.

## Stop

- A missing expectation source is an open question, not a Bug.
- A new capability is a Feature child; a non-deterministic signature is not rejected here and is recorded for the Experiment child rule.
- No RED, fix, new behavior, architecture decision, or scope expansion.
- Never self-accept.
