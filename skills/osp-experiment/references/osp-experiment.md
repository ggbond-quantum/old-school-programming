# OSP Experiment

An Experiment is an evidence work item: it answers one question under a
pre-registered protocol and ships no product code. It is a child of a Bug or
Feature item, or a standalone hypothesis test. Lifecycle:
intake -> framing -> protocol -> instrument RED->GREEN -> run -> measure ->
analyze -> verdict -> writeback -> close.

## Entry

Run `/osp-triage` to record type `experiment`, mode (`diagnostic` or
`validation`), family, size, decision class, attention budget, links,
capabilities, and `--parent K<n>` when it is a child; create `K<n>` and move it
to `doing`. Then choose the lane with the rubric in `../osp-triage/triage.md`.

## Lane selection

| Question | Lane | Typical parent | Output |
|---|---|---|---|
| Why does this happen / can we reproduce it? | `routes/experiment-diagnostic.md` | non-deterministic Bug, standalone reproduction | `cause-found` / `signature-found` / `not-reproduced` |
| Is the hypothesis true / which candidate is better / is the algorithm valid? | `routes/experiment-validation.md` | Feature spike, standalone hypothesis | `adopt` / `reject` / `iterate` / `inconclusive` |

## Size route

| Size | Lane | Notes |
|---|---|---|
| T-small | either lane | compressed protocol; a diagnostic aims <=500 words |
| T-medium | either lane | full protocol; the Bug diagnostic cap is T-medium |
| T-large | validation | full protocol + reviewer protocol design review; Feature / standalone only |

A Bug diagnostic child is capped at T-medium; a larger diagnosis re-grades the
parent Bug to T-large and enters its refactor lane.

## Gates

- Pre-registration gate: the validation lane commits `## Pre-registration`
  before the first run and records `frozen_at: <commit>`; a post-run change is a
  new Experiment child.
- Instrument gate: a known-answer test (RED fails, GREEN passes), a determinism
  check, and a candidate sanity check before the real run.
- Run gate: every attempt is recorded; environment retries are recorded; a
  budget/timeout stop is `incomplete` with no verdict.
- Analysis gate: the pre-registered decision order is applied; post-run analysis
  is labelled exploratory and cannot change the verdict.
- Verdict/finding gate: the client owns the validation verdict; a diagnostic
  finding is reviewer-signed; the parent's acceptance is the human value gate.
- Workspace gate: `experiments/K<n>-<slug>/` holds the instrument, analysis,
  results, and `evidence.json`; no product code or dependency change.
- Merge gate: a child Experiment never merges separately; a standalone
  Experiment's merge is folded into the verdict/writeback.

## Experiment checks

The reviewer evidence check verifies the frozen pre-registration commit,
instrument RED/GREEN, candidate sanity, a reproducible run record, analysis
adherence, no cherry-picked runs, and no product code (details below).

## Experiment freeze and evidence

The Spec's `## Pre-registration` is committed before the first run and its
front-matter records `frozen_at: <commit>`; the three instrument-evidence
layers, the `experiments/K<n>-<slug>/` layout, the product-build exclusion, and
the verdict/finding enums are owned by `skills/osp-experiment/SKILL.md` and its
routes.

## Budget

A standalone/own-verdict validation uses 3 human touches (framing, protocol,
verdict); T-small may batch framing + protocol -> 2. A standalone diagnostic uses
0–1. A child is covered by the parent's gates: 0 extra touches unless it changes
the parent's metric, threshold, stopping rule, budget, or scope (+1 protocol
touch). The child Spec records `protocol_source: K<parent>`.

## Parent links

- A non-deterministic Bug creates a diagnostic child (`parent=K<bug>`,
  `blocked_by=K<bug>`); the Bug stays `blocked` until the finding returns.
  The diagnostic finding is reviewer-signed; the Bug acceptance is the human
  gate.
- A Feature spike creates a validation child (`parent=K<feature>`); the result
  returns to the Feature's decision; a scope change follows the Feature's
  size/refactor path.
- A standalone hypothesis is its own `K<n>` on an `exp/K<n>-<slug>` branch; it
  is its own parent and carries its own 2–3 touches.

## Boundaries

- No production code or dependency change; a reusable instrument is promoted by
  a Feature child.
- No Bug fix; return the finding to the parent Bug.
- No algorithm formalization; the metric and protocol belong to this
  experiment's own pre-registration.
- No protocol edits after the run; a change is a new experiment.
- No self-acceptance; the client gives the validation verdict.
- No merge of its own branch when it has a parent.

## References

- Diagnostic lane: `routes/experiment-diagnostic.md`
- Validation lane: `routes/experiment-validation.md`
- Shared gates: `../osp-workflow/protocol.md`
- Size rubric: `../osp-triage/triage.md`
- Instrument RED/GREEN: `../osp-build/references/osp-tdd.md`
- Spec template: `templates/spec/experiment-spec.md`
- Attention tickets: `/osp-attention`
