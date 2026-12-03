---
name: osp-experiment
description: 'Run an Experiment work item: design and execute a hypothesis test, a controlled-variable experiment, or an algorithm validation, with a pre-registered protocol and an instrument proven by RED/GREEN. Use when a question needs evidence rather than production code, including a non-deterministic Bug, a Feature spike, or an Algorithm validation. Not for new product behavior (osp-feature), a reproducible defect fix (osp-bug), or algorithm formalization (osp-algorithm).'
---

# OSP Experiment

## Overview

An Experiment is an evidence work item. It answers a question under a
pre-registered protocol; it does not ship product code. It is a child of a Bug,
Feature, or Algorithm work item, or a standalone hypothesis test.

This is **basic content**. The detailed stage table and role handoffs are owned
by a separate Experiment design session; this skill makes the workflow
triggerable and records the contract.

## First step

Run `/osp-triage` to record type `experiment`, family, size, decision class,
attention budget, links, capabilities, and the parent. Create `K<n>` with
`--parent K<parent>` when it is a child; set `blocked_by` the parent's protocol
approval.

## Parent and child

- A Bug with a non-deterministic failure → Experiment child.
- A Feature spike → Experiment child.
- An Algorithm validation → Experiment child.
- The parent stays blocked until the experiment returns; the parent closes only
  when every child is done.

## High-level stages

| # | Stage | Output |
|---|---|---|
| 1 | Question / hypothesis | One falsifiable question in the Experiment Spec |
| 2 | Protocol | Variables, controls, metric, stopping rule, compute budget; client approval |
| 3 | Instrument TDD | RED/GREEN for the measurement or data pipeline; the instrument, not the hypothesis, is the TDD target |
| 4 | Run | Exact command, data version, raw numbers |
| 5 | Verdict | Adopt / reject / iterate; the client owns the verdict |
| 6 | Writeback | Update the parent Spec/Algorithm Note; record the evidence and any follow-up |

## Primary document

- `docs/specs/<yyyy-mm-dd>-<slug>.md` from `templates/experiment-spec.md`.
- The board row carries `parent` and `blocked_by`.
- No production code; prototype or scratch code stays out of the product
  branch.

## Shared gates

- `../osp-workflow/protocol.md` — commit requests, worklog, review, merge,
  accept, stage handoff.
- The parent workflow owns the parent's primary document; the Experiment owns
  its Spec and evidence.

## Boundaries

- No production feature or bug fix; use `osp-feature` / `osp-bug`.
- No algorithm formalization; `osp-algorithm` owns the metric, baseline,
  candidates, and protocol parent.
- No protocol edits after the run; a change is a new experiment.
- No self-acceptance; the client gives the verdict.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.
