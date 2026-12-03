---
id: algorithm-<yyyy-mm-dd>-<title-slug>
type: algorithm
work_item: <K<n>>
status: draft
supersedes: null
owner: algo-designer
created: <yyyy-mm-dd>
---

<!--
Template: Algorithm Note | Word budget: aim <= 800 words.
Naming: docs/algorithms/<yyyy-mm-dd>-<title>.md.
Status: draft | accepted. The human accepts; the agent never self-accepts.
An Algorithm item is a decision work item; its experiments are child K<n> rows.
-->

# Algorithm Note: <title>

- Date: <yyyy-mm-dd>
- Status: draft | accepted
- Traces to: <PRD / TRD / Spec / question>

## Problem

<Input, output, objective, constraints. One paragraph each, no method yet.>

## Metric (client-defined)

<The metric the client chose, its direction, and the acceptance threshold.
Never infer the objective from the code.
Brief before the ticket: plain-language restatement, candidate table with
directions and failure modes, 1–3 self-check questions.>

## Baseline

<The current method, its measured value with the same metric, the exact command,
and the data version.>

## Candidates

- <candidate A> — trade-offs, failure modes.
- <candidate B> — trade-offs, failure modes.

At least two candidates; a single candidate is a decision, not an algorithm
experiment.

## Protocol (pre-registered)

<Hypothesis, data, split, metric, stopping rule, and compute budget. Freeze this
section before the first run; changes after the run require a new experiment.
Brief before the ticket: the protocol points in plain words — what
pre-registration means and why the protocol freezes — plus self-check
questions.>

## Instrument TDD

<The evaluation/data-pipeline tests. RED: the failing test and output. GREEN:
the same test passing. The hypothesis is not the test target; the instrument is.>

## Results

<Exact command, data version, raw numbers, and enough detail to reproduce. A
rejected hypothesis is a successful experiment when the instrument is sound.>

## Verdict

<adopt | reject | iterate, with evidence. State what changes and what does not.
Brief before the ticket: what each option — adopt / reject / iterate — sets in
motion next; a rejected hypothesis is a successful experiment when the
instrument is sound.>

## Plain-language summary (mandatory, ≤ 150 words)

<For the client to accept the note from. Beginner reader, style rules in
skills/osp-workflow/teaching.md: the problem, the metric, what was tried, the
verdict, and why. Rolls up the gate briefs above.>

## Propagation

<Downstream Specs, ADRs, or TRDs updated, or marked unaffected.>

## Links

- Child experiments: <K<n>, K<n>
- blocked_by: <K<n> | none
- informed_by: <K<n> | none
