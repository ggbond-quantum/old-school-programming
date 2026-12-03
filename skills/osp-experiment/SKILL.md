---
name: osp-experiment
description: 'Run an Experiment work item: a diagnostic reproduction or a pre-registered validation. Use when a question needs evidence rather than production code, including a non-deterministic Bug, a Feature spike, an Algorithm validation, or a standalone hypothesis. Not for new product behavior (osp-feature), a reproducible defect fix (osp-bug), or algorithm formalization (osp-algorithm).'
---

# OSP Experiment

## Overview

An Experiment is an evidence work item. It answers one question under a
pre-registered protocol; it does not ship product code. It is a child of a Bug,
Feature, or Algorithm work item, or a standalone hypothesis test. The lifecycle
is intake → framing → protocol → instrument RED→GREEN → run → measure → analyze
→ verdict → writeback → close.

## First step

Run `/osp-triage` to record type `experiment`, mode (`diagnostic` or
`validation`), family, size, decision class, attention budget, links,
capabilities, and `--parent K<n>` when it is a child; create `K<n>` and move it
to `doing`. Then use the Experiment rubric in `../osp-triage/triage.md` and
choose the lane.

## Lane selection

| Question | Lane | Typical parent | Output |
|---|---|---|---|
| Why does this happen / can we reproduce it? | `routes/experiment-diagnostic.md` | non-deterministic Bug, standalone reproduction | `cause-found` / `signature-found` / `not-reproduced` |
| Is the hypothesis true / which candidate is better / is the algorithm valid? | `routes/experiment-validation.md` | Algorithm, Feature spike, standalone hypothesis | `adopt` / `reject` / `iterate` / `inconclusive` |

A controlled-variable experiment uses the validation lane with an explicit
independent/dependent/control variable set.

## Size route

| Size | Lane | Notes |
|---|---|---|
| T-small | either lane | compressed protocol; a diagnostic aims <=500 words; a validation may batch framing + protocol |
| T-medium | either lane | full protocol; the Bug diagnostic cap is T-medium |
| T-large | validation | full protocol + reviewer protocol design review; Algorithm / Feature / standalone only |

A Bug diagnostic child is capped at T-medium; a larger diagnosis re-grades the
parent Bug to T-large and enters `bug-architecture.md`.

## Contract

- **Pre-registration.** The validation lane writes hypothesis, variables,
  data/split, metric/baseline, decision rule, run protocol, compute budget,
  analysis plan, and instrument plan. The `## Pre-registration` section is
  committed before the first run and front-matter records `frozen_at: <commit>`.
  A post-run protocol change is a new Experiment child.
- **Three-layer instrument evidence.** (1) A known-answer test on a tiny fixture
  with a hand-computed expected result: RED fails, GREEN passes. (2) A
  determinism check; a stochastic instrument records N-run variance. (3) A
  candidate implementation sanity check on a tiny fixture/golden case before the
  real run. A failed sanity check is an implementation bug, not evidence against
  the hypothesis.
- **Run record.** Every run records attempt, command, start/end, exit,
  environment, data version, status, and artifact path. Environment failures may
  retry from a checkpoint and are recorded; code/metric/instrument failures stop
  and return to the owning stage; a budget/timeout stop reports `incomplete` and
  produces no verdict.
- **Analysis.** Report per-run raw numbers, n, dispersion, and per-pair deltas;
  apply the pre-registered decision order (critical → primary metric → secondary
  metrics → cost/latency → confirmation). Post-run analysis is exploratory and
  cannot change the verdict.
- **Verdict/finding.** The client owns the validation verdict; a diagnostic
  finding is reviewer-signed and the parent's acceptance is the human value
  gate. `iterate` closes the current experiment and creates a new child with a
  new protocol.
- **Workspace.** `experiments/K<n>-<slug>/` holds the Spec, instrument,
  analysis, results, and `evidence.json` on the parent's single working branch;
  large/sensitive raw data lives in the gitignored
  `.osp/experiments/K<n>/runs/`. `experiments/` is excluded from the product
  build. No product code or product dependency changes.

## Budget

A standalone/own-verdict validation uses 3 human touches (framing, protocol,
verdict); T-small may batch framing + protocol → 2. A standalone diagnostic uses
0–1. A child Experiment is covered by the parent's gates: 0 extra touches unless
it changes the parent's metric, direction, threshold, stopping rule, budget, or
scope, which adds 1 protocol touch. The child Spec records
`protocol_source: K<parent>`. Merge is folded into the verdict/writeback; the
verdict ticket authorizes the evidence-branch merge.

## Handoffs

- A non-deterministic/performance Bug creates a diagnostic child
  (`parent=K<bug>`, `blocked_by=K<bug>`); the Bug stays `blocked` until the
  finding returns.
- A Feature spike creates a validation child (`parent=K<feature>`); the result
  returns to the Feature's decision.
- An Algorithm validation creates a validation child
  (`parent=K<algorithm>`) within the parent's approved protocol envelope.
- A standalone hypothesis is its own `K<n>` on an `exp/` branch.

## Detailed route

- `routes/experiment-diagnostic.md` — the diagnostic stage table and AM checklist.
- `routes/experiment-validation.md` — the validation stage table and AM checklist.
- Shared protocol: `../osp-workflow/protocol.md`.
- Size rubric: `../osp-triage/triage.md`.
- Attention tickets and checkpoints: `/osp-attention`.

## Boundaries

- No production code or product dependency change; a reusable instrument is
  promoted by a Feature child.
- No Bug fix; return the finding to the parent Bug.
- No algorithm formalization; `osp-algorithm` owns the metric, baseline,
  candidates, and parent protocol.
- No protocol edits after the run; a change is a new experiment.
- No self-acceptance; the client gives the validation verdict.
- No merge of its own branch when it has a parent.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.
