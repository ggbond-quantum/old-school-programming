---
id: spec-<yyyy-mm-dd>-<title-slug>
type: spec
work_item: <K<n>>
status: draft
supersedes: null
owner: r-analyst
created: <yyyy-mm-dd>
---

<!--
Template: Experiment Spec | Word budget: aim <= 600 words.
Naming: docs/specs/<yyyy-mm-dd>-<title>.md.
The Experiment is a child work item: board row type=experiment, parent=K<algorithm>.
Pre-register the protocol before the run; the instrument is the TDD target.
-->

# Spec: Experiment — <title>

- Date: <yyyy-mm-dd>
- Status: draft | active | satisfied
- Parent algorithm: <K<n>>
- Traces to: <Algorithm Note>

## Hypothesis

<One falsifiable sentence. The experiment can reject it and still succeed.>

## Data and split

<Data source, version, split, leakage checks, and what is held out.>

## Metric and baseline

<The parent's metric, the baseline value, and the acceptance threshold.>

## Instrument (RED -> GREEN)

<The evaluation/data-pipeline tests. RED: failing test and output. GREEN: same
test passing. The instrument must be trustworthy before the run.>

## Protocol and stopping rule

<The pre-registered run: command, parameters, stopping rule, and what counts as
a completed run. Freeze before running.>

## Compute budget

<Time, hardware, and cost ceiling. A run that exceeds it stops and reports.>

## Pre-registration (frozen)

<Copy the protocol and metric here unchanged before the first run. Any later
change is a new experiment, not an edit.>

## Results

<Exact command, data version, raw numbers, and enough detail to reproduce.>

## Verdict

<adopt | reject | iterate, with evidence. The verdict goes to the parent
Algorithm Note.>

## Links

- Parent: <K<n>>
- blocked_by: <K<n> | none
- informed_by: <K<n> | none
