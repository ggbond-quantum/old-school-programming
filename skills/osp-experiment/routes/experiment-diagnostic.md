# Experiment Diagnostic Lane

This route is loaded by `osp-experiment` after triage when the question is
"why does this happen / can we reproduce it?". It returns a cause or a
deterministic failure signature to the parent Bug. Shared gates live in
`../../osp-workflow/protocol.md`; the Experiment rubric lives in
`../../osp-triage/triage.md`.

## Stage table

| # | Stage | Owner | Artifact | Gate | Human |
|---|---|---|---|---|---|
| 1 | intake | router | `K<n>`, mode=diagnostic, parent Bug, size T-small/T-medium | intake | 0 |
| 2 | framing | engineer (pm worker lead only if the question is ambiguous) | failure signature, conditions, N, environment, what counts as a cause/signature | framing (the parent Bug already confirmed the question) | 0 |
| 3 | protocol | engineer + worker lead records | N-run plan, seed/environment, instrumentation, stopping rule, compute budget | protocol (worker lead approves; no client touch) | 0 |
| 4 | instrument RED→GREEN | engineer (`osp-build` TDD loop) | signature detector/capture harness with a known-answer test and a determinism check | review baseline | 0 |
| 5 | run | engineer | Run record; environment retries | run | 0 |
| 6 | measure/analyze | engineer | failure rate, conditions, correlation, minimal repro | review baseline | 0 |
| 7 | finding | reviewer | `cause-found` / `signature-found` / `not-reproduced` | review (evidence) | 0 |
| 8 | writeback/close | worker lead / reviewer; router closes | parent Bug Spec RED/root cause/signature, docs index, worklog | done | 0 |

## Gates

- Human budget: 0 touches. The parent Bug already confirmed the question and
  owns acceptance; the worker lead records the protocol approval instead of
  opening a client ticket.
- Protocol: recorded and worker-lead-approved before the first run. It names N,
  seed/environment, instrumentation, stop rule, and budget; the method belongs
  to the protocol and the `osp-build` TDD loop.
- Finding: `signature-found` is enough to return a deterministic signature when
  the cause is unknown; `cause-found` requires a causal chain with `file:line`
  evidence.
- Evidence: every attempt is in the Run record; no cherry-picked runs. A
  failure that cannot be reproduced is reported as `not-reproduced`, never
  hidden or padded.
- Instrument: the signature detector or capture harness gets a known-answer
  test (a seeded failure must be detected) and a determinism check.
- Failure classification: environment failure -> retry from the checkpoint and
  record; code/instrument failure -> stop and fix the instrument; budget/timeout
  -> stop, report incomplete, no finding.
- Scope change: a finding that implies a behavior change follows the parent
  Bug's scope-change -> Feature child rule; the diagnostic does not fix the
  defect.
- T-large re-grade: a diagnosis that needs T-large re-grades the parent Bug to
  T-large and enters its architecture lane; the diagnostic may remain a child.
- No product code: the detector and scripts live in
  `experiments/K<n>-<slug>/`; the product dependency manifest is unchanged.

## Route checklist

- [ ] Triage recorded type `experiment`, mode `diagnostic`, parent Bug, size
      T-small/T-medium, links, and capabilities.
- [ ] The reproduction framing names the failure signature, conditions, N, and
      environment; no new client touch.
- [ ] The protocol (N, seed, instrumentation, stop rule, budget) is recorded and
      worker-lead-approved before the first run.
- [ ] The instrument has known-answer RED/GREEN and a determinism check.
- [ ] Every run is in the Run record; environment retries are recorded; no
      cherry-picked runs.
- [ ] The reviewer signed the finding; the worker lead did not sign it.
- [ ] The parent Bug Spec is updated with the RED/root cause/signature and the
      Bug resumes; a scope change created a Feature child.
- [ ] No production code, no product dependency change, no server/CLI/daemon.

## Refs

- Entry: `../SKILL.md`
- Protocol: `../../osp-workflow/protocol.md`
- Rubric: `../../osp-triage/triage.md`
- Bug route: `../../osp-bug/routes/bug-agile.md`
- Validation lane: `experiment-validation.md`
