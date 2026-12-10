# Experiment Validation Lane

This route is loaded by `osp-experiment` after triage when the question is
"is the hypothesis true / which candidate is better / is the algorithm valid?".
It returns a verdict to the parent Algorithm, Feature, or standalone item.
Shared gates live in `../../osp-workflow/protocol.md`; the Experiment rubric
lives in `../../osp-triage/triage.md`.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router (delivery parent) / decision lead (algorithm child) | `K<n>`, mode=validation, size, parent, budget | intake | 0 |
| 2 | framing | pm worker lead / algo-designer + client | hypothesis, variables, metric, decision impact | framing | 1 |
| 3 | protocol + freeze | owner + client | full pre-registration; requirement commit; `frozen_at: <commit>` | protocol + readiness | 1 |
| 4 | instrument RED→GREEN + candidate sanity | engineer (`osp-tdd`) | known-answer RED/GREEN, determinism, tiny-fixture sanity | review baseline | 0 |
| 5 | run | engineer | Run record; failure classification | run | 0 |
| 6 | measure | engineer | raw numbers, artifacts, `evidence.json` with hashes | review baseline | 0 |
| 7 | analyze | engineer / owner | pre-registered analysis, decision order, exploratory labels | review baseline | 0 |
| 8 | verdict | client | `adopt` / `reject` / `iterate` / `inconclusive` | verdict | 1 |
| 9 | writeback/close | worker lead / reviewer; router closes | parent doc, docs index, worklog; iterate → new child | done | 0 |

## Rules

- **Full pre-registration.** Hypothesis; variables (independent/dependent/
  control); data source, version, split, and leakage checks; metric and baseline;
  decision rule (primary threshold, critical failures, cost/latency ceilings,
  and what result would change the verdict); run protocol (command, parameters,
  seed, N repeats, order, stopping rule); compute/cost budget; analysis plan
  (raw numbers, n, dispersion, paired/blocked comparison, decision order); and
  instrument plan (known-answer, determinism, candidate sanity). A T-small
  experiment may use a compressed subset, but it still freezes that subset.
- **Git-commit freeze.** Commit the Spec with `## Pre-registration` before the
  first run; front-matter records `frozen_at: <commit>`. Any change after the
  run is a new Experiment child, not an edit.
- **Three-layer instrument evidence.** (1) A known-answer test on a tiny fixture
  with a hand-computed expected result: RED fails, GREEN passes. (2) A
  determinism check; a stochastic instrument records N-run variance. (3) A
  candidate implementation sanity check on a tiny fixture/golden case before the
  real run. A failed sanity check is an implementation bug, not evidence against
  the hypothesis; the run does not count toward the verdict.
- **Run record and failure classification.** Each attempt records the command,
  start/end, exit, environment, data version, status, and artifact path.
  Environment failures may retry from a checkpoint and are recorded; code/
  metric/instrument failures stop and return to the owning stage; a budget or
  timeout stop reports `incomplete` and produces no verdict.
- **Analysis and decision order.** Report per-run raw numbers, n, dispersion
  (min/max or mean ± stdev), and per-pair deltas for paired runs. Apply the
  pre-registered order: critical failures → primary metric → secondary metrics →
  cost/latency → confirmation. Post-run analysis is exploratory and cannot
  change the verdict. Statistical tests are optional and must be pre-registered.
- **Verdict.** The client owns `adopt` / `reject` / `iterate` / `inconclusive`.
  `iterate` closes the current experiment and creates a new Experiment child
  with a new protocol; `inconclusive` closes with evidence and no decision. The
  agent never self-accepts.
- **Budget.** A standalone/own-verdict experiment uses 3 human touches
  (framing, protocol, verdict); T-small may batch framing + protocol → 2. A
  child within the parent's protocol envelope adds 0; an envelope or scope
  change adds 1 protocol touch. The child Spec records
  `protocol_source: K<parent>`.
- **Branch and merge.** A child experiment commits on the parent's single
  working branch (`feat/`, `fix/`, `algo/`, or `exp/`) and never merges
  separately. A standalone `exp/K<n>-<slug>` branch merges once at close,
  folded into the verdict/writeback; the verdict ticket authorizes the merge.
- **T-large design review.** For a T-large experiment, the reviewer reviews the
  protocol (confounds, sample/repeat size, stopping rule, cost) before the run.
  This is agent-side and does not add a human touch.
- **No product code.** The instrument, run scripts, and analysis live in
  `experiments/K<n>-<slug>/`; the product build and dependency manifests are
  unchanged. A reusable instrument is promoted by a Feature child.

## Route checklist

- [ ] Triage recorded type `experiment`, mode `validation`, size, parent,
      budget, links, and capabilities.
- [ ] The framing records the hypothesis, variables, metric owner, and decision
      impact; the client confirmed it once.
- [ ] The pre-registration is complete and committed before the first run;
      `frozen_at` cites the commit.
- [ ] The instrument has known-answer RED/GREEN, a determinism check, and a
      candidate sanity check.
- [ ] The Run record covers every attempt; environment retries are recorded; a
      budget/timeout stop is `incomplete`, not a verdict.
- [ ] The analysis follows the pre-registered plan and decision order; any
      post-run analysis is labelled exploratory.
- [ ] The client gave the verdict; `iterate` created a new child and the current
      experiment closes.
- [ ] The parent document is updated; a standalone experiment's evidence branch
      merged once; a child experiment did not merge separately.
- [ ] The reviewer evidence check is recorded; the worker lead did not sign it.
- [ ] No production code, no product dependency change, no server/CLI/daemon.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Rubric: `../../osp-triage/triage.md`
- Diagnostic lane: `experiment-diagnostic.md`
- Template: `../../templates/spec/experiment-spec.md`
