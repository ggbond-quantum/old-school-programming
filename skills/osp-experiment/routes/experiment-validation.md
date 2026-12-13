# Experiment Validation Lane

This route is loaded by `osp-experiment` after triage when the question is
"is the hypothesis true / which candidate is better / is the algorithm valid?".
It returns a verdict to the parent Feature or the standalone item.
Shared gates live in `../../osp-workflow/protocol.md`; the Experiment rubric
lives in `../../osp-triage/triage.md`.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | `K<n>`, mode=validation, size, parent, budget | intake | 0 |
| 2 | framing | pm worker lead + client | hypothesis, variables, metric, decision impact | framing | 1 |
| 3 | algorithm design (conditional) | algo-designer (PM-dispatched) | Algorithm Note draft: formal problem, metric, baseline, candidate table; or a recorded design waiver for a non-algorithm validation | delta | 0 |
| 4 | protocol + freeze | pm worker lead + client | full pre-registration; requirement commit; `frozen_at: <commit>` | protocol + readiness | 1 |
| 5 | instrument RED→GREEN + candidate sanity | engineer (`osp-build` TDD loop) | known-answer RED/GREEN, determinism, candidate sanity | review baseline | 0 |
| 6 | run | engineer | Run record; failure classification | run | 0 |
| 7 | measure | engineer | raw numbers, artifacts, `evidence.json` with hashes | review baseline | 0 |
| 8 | analyze | engineer | pre-registered analysis, decision order, exploratory labels | review baseline | 0 |
| 9 | review | reviewer | evidence check: pre-registration, Run record, analysis, and the design artifact or waiver | review baseline | 0 |
| 10 | verdict | client (PM presents) | `adopt` / `reject` / `iterate` / `inconclusive` | verdict | 1 |
| 11 | commit batch | pm worker lead | Protocol, evidence, analysis, and worklog | commit | 0 |
| 12 | writeback/close | pm / reviewer; router closes | parent doc, docs index, worklog; iterate -> new child | done | 0 |

The PM owns framing, the protocol gate, the client rounds, and the commit. The
algorithm designer is dispatched only when the experiment has algorithm
content; otherwise the waiver is recorded in `.osp/plan.md`.

## Gates

- Worker order: `PM -> Algorithm Designer (when algorithm content) -> Engineer
  -> Reviewer -> PM`. The PM is the single client interface and the only
  committer; the router closes.
- Design: an algorithm validation dispatches `algo-designer` for the formal
  problem, metric, baseline, and candidate table before the protocol; a
  non-algorithm validation records the design waiver.
- Pre-registration: the full protocol is written from
  `templates/spec/experiment-spec.md` and committed before the first run; the
  front-matter records `frozen_at: <commit>`. A post-run change is a new
  Experiment child, not an edit.
- Instrument: known-answer RED/GREEN on a tiny fixture, a determinism check, and
  a candidate sanity check before the real run. A failed sanity check is an
  implementation bug, not evidence against the hypothesis; the run does not
  count.
- Run record: each attempt records the command, start/end, exit, environment,
  data version, status, and artifact path. Environment failures may retry from a
  checkpoint and are recorded; code/metric/instrument failures stop; a budget or
  timeout stop reports `incomplete` with no verdict.
- Analysis: the pre-registered decision order is applied; post-run analysis is
  exploratory and cannot change the verdict. Statistical tests are optional and
  must be pre-registered.
- Review: the reviewer checks the pre-registration, the Run record, the
  analysis, and the design artifact or waiver before the verdict ticket opens.
- Verdict: the client owns `adopt` / `reject` / `iterate` / `inconclusive`; the
  PM presents the round. `iterate` closes the current experiment and creates a
  new Experiment child with a new protocol; `inconclusive` closes with evidence
  and no decision.
- Budget: a standalone/own-verdict experiment uses 3 human touches (framing,
  protocol, verdict); T-small may batch framing + protocol -> 2. A child within
  the parent's protocol envelope adds 0; an envelope or scope change adds 1
  protocol touch. The child Spec records `protocol_source: K<parent>`.
- Branch and merge: a child experiment commits on the parent's working branch
  and never merges separately. A standalone `exp/K<n>-<slug>` branch merges once
  at close, folded into the verdict/writeback.
- T-large design review: the reviewer reviews the protocol (confounds,
  sample/repeat size, stopping rule, cost) before the run.
- No product code: the instrument, run scripts, and analysis live in
  `experiments/K<n>-<slug>/`; the product build and dependency manifests are
  unchanged.

## Route checklist

- [ ] Triage recorded type `experiment`, mode `validation`, size, parent,
      budget, links, and capabilities.
- [ ] The PM owns framing; the framing records the hypothesis, variables,
      metric owner, and decision impact; the client confirmed it once.
- [ ] Algorithm content dispatched `algo-designer` before the protocol; a
      non-algorithm validation recorded the design waiver.
- [ ] The pre-registration is complete and committed before the first run;
      `frozen_at` cites the commit.
- [ ] The instrument has known-answer RED/GREEN, a determinism check, and a
      candidate sanity check.
- [ ] The Run record covers every attempt; environment retries are recorded; a
      budget/timeout stop is `incomplete`, not a verdict.
- [ ] The analysis follows the pre-registered plan and decision order; any
      post-run analysis is labelled exploratory.
- [ ] The reviewer evidence check is recorded before the verdict; the worker
      lead did not sign it.
- [ ] The PM presented the verdict round; `iterate` created a new child and the
      current experiment closes.
- [ ] The PM committed the post-review batch; the parent document is updated; a
      standalone experiment's evidence branch merged once; a child experiment
      did not merge separately.
- [ ] No production code, no product dependency change, no server/CLI/daemon.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Rubric: `../../osp-triage/triage.md`
- Diagnostic lane: `experiment-diagnostic.md`
- Template: `../../templates/spec/experiment-spec.md`
