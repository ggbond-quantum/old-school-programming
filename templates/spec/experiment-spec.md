---
id: spec-<yyyy-mm-dd>-<title-slug>
type: spec
work_item: <K<n>>
status: draft
supersedes: null
owner: <r-analyst | algo-designer | engineer>
created: <yyyy-mm-dd>
mode: diagnostic | validation
frozen_at: none
protocol_source: none
---

<!--
Template: Experiment Spec | Word budget: aim <=800; a T-small diagnostic aims
<=500.
Naming: docs/specs/<yyyy-mm-dd>-<title>.md.
The Experiment is an evidence work item: a child of a Bug, Feature, or Algorithm,
or a standalone hypothesis. It does not ship product code.
Mode diagnostic: return a cause or a deterministic signature to the parent Bug.
Mode validation: return adopt / reject / iterate / inconclusive.
Commit the Pre-registration section before the first run; fill frozen_at with the
commit hash. A later change is a new Experiment child.
-->

# Spec: Experiment — <title>

- Date: <yyyy-mm-dd>
- Status: draft | active | satisfied
- Mode: diagnostic | validation
- Parent: <K<n>> | none
- Traces to: <parent Spec / Algorithm Note / Bug Spec>

## Question / Hypothesis

<One falsifiable question or sentence. A validation experiment can reject the
hypothesis and still succeed. A diagnostic experiment asks why something happens
or what makes it reproducible.>

## Mode and parent

<diagnostic | validation; the parent K<n> and its type; `protocol_source` when
the parent protocol covers this experiment; what returns to the parent.>

## Variables and controls

<Validation: independent, dependent, and control variables; what is held fixed.
Diagnostic: the conditions, environment, and instrumentation that vary, and what
is held fixed. A controlled-variable experiment must name every variable.>

## Data and split

<Data source, version, split, leakage checks, and what is held out. Diagnostic:
the fixtures, seeds, and environment used to capture the failure.>

## Metric and baseline

<Validation: the parent's metric, direction, baseline value, and acceptance
threshold. Diagnostic: the failure rate, signature, or reproduction rate, and
the baseline environment. Never invent the metric; the client or the parent
Algorithm Note owns it.>

## Decision rule

<Validation: the primary metric threshold, critical failures, cost/latency
ceilings, and what result would change the verdict. Diagnostic: what counts as
`cause-found`, `signature-found`, or `not-reproduced`, including the minimum N
and failure count.>

## Instrument (three layers)

<The instrument is the TDD target, not the hypothesis.
1. Known-answer test: a tiny fixture with a hand-computed expected result. RED:
   the failing test and output. GREEN: the same test passing.
2. Determinism: the same input twice produces the same output; a stochastic
   instrument records N-run variance.
3. Candidate sanity: the candidate implementation passes a tiny fixture/golden
   case before the real run. A sanity failure is an implementation bug, not
   evidence against the hypothesis.>

## Protocol and stopping rule

<The pre-registered run: exact command, parameters, seed, N repeats, order,
stopping rule, and what counts as a completed run. Diagnostic: the default N=10,
minimum 3 runs, and early stop after 3 failures unless overridden here.>

## Compute budget

<Time, hardware, data, and cost ceiling. A run that exceeds it stops and reports
`incomplete`; it does not produce a verdict.>

## Pre-registration (frozen)

<Copy the protocol, metric, decision rule, and analysis plan here unchanged
before the first run. Commit this section and record the hash in `frozen_at`.
Any later change is a new experiment, not an edit.>

## Run record

| Attempt | Command | Start | End | Exit | Environment | Data version | Status | Artifact |
|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | |

<Every attempt is recorded, including environment retries and failures.
`experiments/K<n>-<slug>/evidence.json` holds the machine-readable sources,
runs, metrics, analysis, and outcome; large or sensitive raw data stays in the
gitignored `.osp/experiments/K<n>/runs/` with hashes in the manifest.>

## Results

<Raw numbers per run, the exact command, the data version, and enough detail to
reproduce. Include negative and inconclusive results.>

## Analysis

<Apply the pre-registered analysis: n, dispersion (min/max or mean ± stdev), and
per-pair deltas for paired runs. Follow the decision order: critical failures →
primary metric → secondary metrics → cost/latency → confirmation. Label any
post-run analysis exploratory; it cannot change the verdict.>

## Verdict / Finding

<Validation: adopt | reject | iterate | inconclusive, with evidence. `iterate`
closes this experiment and creates a new child with a new protocol; the agent
never self-accepts; the client owns the verdict.
Diagnostic: cause-found | signature-found | not-reproduced, with the causal chain
(`file:line`) or the deterministic signature; the reviewer signs it and the
parent Bug's acceptance is the human gate.>

## Writeback

<Update the parent document (Bug Spec RED/root cause/signature, Algorithm Note,
Feature Spec, or standalone record), the docs index, and the worklog. Record
follow-ups and any new Experiment child.>

## Links

- Parent: <K<n>> | none
- blocked_by: <K<n>> | none
- informed_by: <K<n>> | none
- protocol_source: <K<n>> | none
- Evidence: `experiments/K<n>-<slug>/evidence.json`
