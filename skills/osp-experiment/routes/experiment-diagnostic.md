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
| 4 | instrument RED→GREEN | engineer (`osp-tdd`) | signature detector/capture harness with a known-answer test and a determinism check | review baseline | 0 |
| 5 | run | engineer | Run record; environment retries | run | 0 |
| 6 | measure/analyze | engineer | failure rate, conditions, correlation, minimal repro | review baseline | 0 |
| 7 | finding | reviewer | `cause-found` / `signature-found` / `not-reproduced` | review (evidence) | 0 |
| 8 | writeback/close | worker lead / reviewer; router closes | parent Bug Spec RED/root cause/signature, docs index, worklog | done | 0 |

## Rules

- **No extra human touch.** The parent Bug already confirmed the question and
  owns acceptance; the diagnostic adds 0 touches. The worker lead records the
  protocol approval instead of opening a client ticket.
- **N-run protocol.** Default N=10, minimum 3 runs, early stop after 3 failures.
  The protocol may override the N, the stop rule, and the environment, but it
  must record them before the first run.
- **Signature before cause.** It is enough to return a deterministic signature
  (`signature-found`) when the cause is not yet known; the Bug can resume RED
  with the signature. `cause-found` requires a causal chain with `file:line`
  evidence.
- **No cherry-picked runs.** Every attempt is in the Run record. A failure that
  cannot be reproduced is reported as `not-reproduced`, never hidden or padded.
- **Instrument evidence.** The signature detector or capture harness gets a
  known-answer test (a seeded failure must be detected) and a determinism check.
  The detector is the TDD target, not the hypothesis.
- **Scope change.** A finding that implies a behavior change follows the Bug's
  scope-change → Feature child rule; the diagnostic does not fix the defect.
- **T-large re-grade.** A diagnosis that needs T-large (cross-module
  instrumentation, a long-running or expensive environment, a possible
  invariant change) re-grades the parent Bug to T-large and enters
  `../../osp-bug/routes/bug-architecture.md`. The diagnostic may remain a child,
  but the Bug lane owns impact analysis, baseline, and scan.
- **Failure classification.** Environment failure (OOM, disk, network,
  preemption) → retry from the checkpoint and record; code/instrument failure →
  stop and fix the instrument; budget/timeout → stop, report incomplete, no
  finding.
- **No product code.** The detector and scripts live in
  `experiments/K<n>-<slug>/`; the product dependency manifest is unchanged. A
  reusable test is promoted by a Feature child.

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
