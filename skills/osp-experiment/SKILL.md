---
name: osp-experiment
description: '[Testing & quality] Run an Experiment work item: diagnostic reproduction or pre-registered validation that produces evidence. Not for features, bugs, or algorithm formalization.'
---

# OSP Experiment

## Trigger

- Run an Experiment work item: diagnostic reproduction or pre-registered
  validation that produces evidence.
- Not for features, bugs, or algorithm formalization.

## Procedure

1. Entry: run `/osp-triage` (type `experiment`, mode `diagnostic`/`validation`,
   `--parent K<n>` for a child) to create `K<n>` and move it to `doing`; choose
   the lane with `../osp-triage/triage.md`. Stages and lifecycle live in the
   route's stage table.
2. Lanes: diagnostic (`routes/experiment-diagnostic.md`, verdicts
   `cause-found` / `signature-found` / `not-reproduced`); validation
   (`routes/experiment-validation.md`, verdicts `adopt` / `reject` /
   `iterate` / `inconclusive`).
3. Size: T-small uses either lane with a compressed protocol; T-medium either
   lane with the full protocol; T-large is validation only with the reviewer
   protocol review. A Bug diagnostic child is capped at T-medium; a larger
   diagnosis re-grades the parent Bug to T-large.
4. Lane gates (freeze, instrument, run, analysis, verdict/finding, workspace,
   merge) live in the two route files. Experiment checks: the reviewer
   verifies the frozen pre-registration commit, instrument RED/GREEN,
   candidate sanity, a reproducible run record, analysis adherence, no
   cherry-picked runs, and no product code.
5. Experiment freeze and evidence (`## Experiment freeze and evidence`): the
   Spec's `## Pre-registration` is committed before the first run with
   front-matter `frozen_at: <commit>`; instruments, run scripts, and analysis
   live in `experiments/K<n>-<slug>/` with no product-build change.
6. Budget and parent-envelope rules: `routes/experiment-validation.md` (Lane
   rules); a standalone diagnostic uses 0–1 touches.
7. Parent links (`## Parent links`): a non-deterministic Bug creates a
   diagnostic child (`parent=K<bug>`, `blocked_by=K<bug>`); the Bug stays
   `blocked` until the reviewer-signed finding returns. A Feature spike
   creates a validation child (`parent=K<feature>`); the result returns to the
   Feature's decision. A standalone hypothesis is its own `K<n>` on an
   `exp/K<n>-<slug>` branch, carrying its own 2–3 touches.
8. Instrument RED/GREEN follows `../osp-build/references/tdd.md`; the Spec
   template is `templates/spec/experiment-spec.md`; attention tickets use
   `/osp-attention`.

## Recipes

| Recipe | Read when |
|---|---|
| `routes/experiment-diagnostic.md` | Diagnostic lane |
| `routes/experiment-validation.md` | Validation lane |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Lane gates, Experiment checks, budget, and parent links: Procedure and the
  route files.

## Stop

- No production code or dependency change; a reusable instrument is promoted
  by a Feature child.
- No Bug fix; return the finding to the parent Bug. No algorithm
  formalization; metric and protocol belong to the pre-registration.
- No protocol edits after the run; a change is a new experiment. No merge of
  its own branch when it has a parent.
- Never self-accept.