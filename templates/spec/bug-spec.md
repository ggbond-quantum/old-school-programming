---
id: spec-<yyyy-mm-dd>-<title-slug>
type: spec
work_item: <K<n>>
status: draft
supersedes: null
owner: pm
created: <yyyy-mm-dd>
severity: <P0 | P1 | P2>
size: <T-small | T-medium | T-large>
size_history: <T-small -> T-medium @ framing (reason) | none>
---

<!--
Template: Bug Spec | Word budget: aim <= 600 words (exclude captured command output).
Naming: docs/specs/<yyyy-mm-dd>-<title>.md.
T-small does not create this file; it uses .osp/plan.md.
A Bug Spec is a Spec variant (type: spec), not a new artifact type.
Root cause is written before GREEN; the regression test stays.
-->

# Spec: Bug — <title>

- Date: <yyyy-mm-dd>
- Status: draft | active | satisfied
- Traces to: <PRD / TRD / Spec / contract / client confirmation>
- Severity: <P0 | P1 | P2>
- Size: <T-small | T-medium | T-large>

## Observed vs expected

- Observed: <what happens, with the failure signature>
- Expected: <what should happen>
- Expectation source: <PRD/TRD/Spec/contract/client confirmation; if the
  expectation is undocumented, where the clarification will land>

## Impact

<The modules and data pipelines the defect touches. T-large names the golden
paths; T-medium may keep this to a short list.>

## Reproduction (RED)

<Command and captured failing output, with the commit or date. For an
intermittent failure, link the Experiment child and the N-run signature.>

## Root cause

<The `file:line` causal chain and why the existing tests missed it. Written
before GREEN.>

## Fix scope

<The exact files/modules in scope. Adjacent defects are new Bug items linked
`informed_by`; structural changes stay inside the T-large refactor lane.>

## Regression (GREEN)

<Test path and passing output; the full-suite result.>

## Behavior baseline (T-large only)

<The public behavior contract, the full suite, and the structure goal; mark the
known defect path. The structural batches must keep the rest green. Remove this
section for T-medium.>

## Acceptance criteria

- [ ] <checkable criterion with the observable evidence that proves it>
- [ ] <checkable criterion>
- [ ] <checkable criterion>

## Review

<Reviewer verdict: RED failed before, GREEN passes, the test exercises the root
cause, and the diff has no unrelated files. Add deep-review findings when the
change crosses modules, a public interface, security, or data loss. T-large adds
the refactor-lens verdict for the structural batches.>

## Write-back check

- [ ] New architectural decision made? → write an ADR (`docs/adr/`)
- [ ] The expectation was undocumented? → update the PRD/TRD (or add the ADR)
- [ ] Project structure changed? → refresh the digest: `python scripts/osp_init.py`
