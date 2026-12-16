# Experiment Validation Lane

Route loaded by `osp-experiment` after triage for hypothesis truth, candidate
comparison, or algorithm validity; it returns a verdict to the parent Feature
or the standalone item. Stage facts live only in the table; shared gates:
`../../osp-workflow/protocol.md`; rubric: `../../osp-triage/triage.md`.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | `K<n>`, mode=validation, size, parent, budget | intake | 0 |
| 2 | framing | pm worker lead + client | hypothesis, variables, metric, decision impact | framing | 1 |
| 3 | algorithm design (conditional) | algo-designer (PM-dispatched) | Algorithm Note draft: formal problem, metric, baseline, candidate table; or a recorded design waiver | delta | 0 |
| 4 | protocol + freeze | pm worker lead + client | full pre-registration; requirement commit; `frozen_at: <commit>` | protocol + readiness | 1 |
| 5 | instrument RED→GREEN + candidate sanity | engineer (`osp-build` TDD loop) | known-answer RED/GREEN, determinism, candidate sanity | review baseline | 0 |
| 6 | run + measure | engineer | Run record with failure classification; raw numbers, `evidence.json` with hashes | review baseline | 0 |
| 7 | analyze | engineer | pre-registered analysis, decision order, exploratory labels | review baseline | 0 |
| 8 | review | reviewer | evidence check: pre-registration, Run record, analysis, design artifact or waiver | review baseline | 0 |
| 9 | verdict | client (PM presents) | `adopt` / `reject` / `iterate` / `inconclusive` | verdict | 1 |
| 10 | commit batch | pm worker lead | Protocol, evidence, analysis, worklog | commit | 0 |
| 11 | writeback/close | pm / reviewer; router closes | parent doc, docs index, worklog; iterate -> new child | done | 0 |

## Lane rules

- Worker order: `PM -> Algorithm Designer (when algorithm content) -> Engineer
  -> Reviewer -> PM`; the PM presents and commits, the router closes. Stage 3
  dispatches `algo-designer` before the protocol or records the design waiver.
- The full protocol (`templates/spec/experiment-spec.md`) is committed before
  the first run; a post-run change is a new Experiment child, not an edit.
- A failed candidate sanity check is an implementation bug, not evidence
  against the hypothesis — the run does not count.
- Each attempt records command, start/end, exit, environment, data version,
  status, artifact path. Environment failures retry from a checkpoint;
  code/metric/instrument failures stop; a budget/timeout stop reports
  `incomplete` with no verdict.
- Post-run analysis is exploratory and cannot change the verdict; statistical
  tests must be pre-registered.
- `iterate` closes this experiment and creates a new Experiment child with a
  new protocol; `inconclusive` closes with evidence, no decision.
- Budget: standalone/own-verdict uses 3 human touches (framing, protocol,
  verdict); T-small may batch framing + protocol -> 2; a child inside the
  parent's protocol envelope adds 0, an envelope or scope change adds 1; the
  child Spec records `protocol_source: K<parent>`.
- A child commits on the parent's working branch and never merges separately;
  a standalone `exp/K<n>-<slug>` branch merges once at close.
- T-large: the reviewer reviews the protocol (confounds, sample/repeat size,
  stopping rule, cost) before the run.
- No product code: the instrument, run scripts, and analysis live in
  `experiments/K<n>-<slug>/`; the product build and dependency manifests are
  unchanged.

## Route checklist

- [ ] Algorithm content dispatched `algo-designer` before the protocol, or the
      design waiver is recorded.
- [ ] The pre-registration is committed before the first run; `frozen_at`
      cites the commit; a budget/timeout stop is `incomplete`, not a verdict.
- [ ] The reviewer evidence check is recorded before the verdict; the PM
      presented it; `iterate` created a new child; no production code or
      dependency change.

## Refs

- Entry: `../SKILL.md`; protocol: `../../osp-workflow/protocol.md`; rubric:
  `../../osp-triage/triage.md`
- Diagnostic lane: `experiment-diagnostic.md`; template:
  `../../templates/spec/experiment-spec.md`