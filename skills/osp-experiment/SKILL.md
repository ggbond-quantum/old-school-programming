---
name: osp-experiment
description: '[Testing & quality] Run an Experiment work item: diagnostic reproduction or pre-registered validation that produces evidence. Not for features, bugs, or algorithm formalization.'
---

# OSP Experiment

An Experiment is an evidence work item: it answers one question under a pre-registered protocol and ships no product code.

## Trigger

- Run an Experiment work item: diagnostic reproduction or pre-registered validation that produces evidence
- Not for features, bugs, or algorithm formalization.

## Procedure

1. Entry: run `/osp-triage` to record type `experiment`, mode (`diagnostic` or `validation`), family, size, decision class, attention budget, links, capabilities, and `--parent K<n>` when it is a child; create `K<n>` and move it to `doing`; choose the lane with the rubric in `../osp-triage/triage.md`. Lifecycle: intake -> framing -> protocol -> instrument RED->GREEN -> run -> measure -> analyze -> verdict -> writeback -> close.
2. Lanes: diagnostic (`routes/experiment-diagnostic.md`) answers "why does this happen / can we reproduce it?" for a non-deterministic Bug or standalone reproduction, outputting `cause-found` / `signature-found` / `not-reproduced`; validation (`routes/experiment-validation.md`) answers "is the hypothesis true / which candidate is better / is the algorithm valid?" for a Feature spike or standalone hypothesis, outputting `adopt` / `reject` / `iterate` / `inconclusive`.
3. Size route: T-small uses either lane with a compressed protocol and a diagnostic aims <=500 words; T-medium uses either lane with the full protocol (the Bug diagnostic cap is T-medium); T-large is validation only with the full protocol plus reviewer protocol design review, for Feature or standalone items. A Bug diagnostic child is capped at T-medium; a larger diagnosis re-grades the parent Bug to T-large and enters its refactor lane.
4. Pre-registration gate: the validation lane commits the `## Pre-registration` section before the first run and records `frozen_at: <commit>`; a post-run change is a new Experiment child.
5. Instrument gate: a known-answer test (RED fails, GREEN passes), a determinism check, and a candidate sanity check before the real run.
6. Run gate: every attempt is recorded and environment retries are recorded; a budget/timeout stop is `incomplete` with no verdict. Analysis gate: the pre-registered decision order is applied; post-run analysis is labelled exploratory and cannot change the verdict.
7. Verdict/finding gate: the client owns the validation verdict; a diagnostic finding is reviewer-signed; the parent's acceptance is the human value gate. Workspace gate: `experiments/K<n>-<slug>/` holds the instrument, analysis, results, and `evidence.json`; no product code or dependency change. Merge gate: a child Experiment never merges separately; a standalone Experiment's merge is folded into the verdict/writeback.
8. Experiment checks: the reviewer evidence check verifies the frozen pre-registration commit, instrument RED/GREEN, candidate sanity, a reproducible run record, analysis adherence, no cherry-picked runs, and no product code.
9. Experiment freeze and evidence (`## Experiment freeze and evidence`): the Spec's `## Pre-registration` is committed before the first run and its front-matter records `frozen_at: <commit>`; the three instrument-evidence layers, the `experiments/K<n>-<slug>/` layout, the product-build exclusion, and the verdict/finding enums are owned by `skills/osp-experiment/SKILL.md` and its routes.
10. Budget: a standalone/own-verdict validation uses 3 human touches (framing, protocol, verdict); T-small may batch framing + protocol -> 2. A standalone diagnostic uses 0–1. A child is covered by the parent's gates: 0 extra touches unless it changes the parent's metric, threshold, stopping rule, budget, or scope (+1 protocol touch). The child Spec records `protocol_source: K<parent>`.
11. Parent links (`## Parent links`): a non-deterministic Bug creates a diagnostic child (`parent=K<bug>`, `blocked_by=K<bug>`); the Bug stays `blocked` until the finding returns, the diagnostic finding is reviewer-signed, and the Bug acceptance is the human gate. A Feature spike creates a validation child (`parent=K<feature>`); the result returns to the Feature's decision; a scope change follows the Feature's size/refactor path. A standalone hypothesis is its own `K<n>` on an `exp/K<n>-<slug>` branch; it is its own parent and carries its own 2–3 touches.
12. Instrument RED/GREEN follows `../osp-build/references/tdd.md`; the Spec template is `templates/spec/experiment-spec.md`. Attention tickets use `/osp-attention`.

## Recipes

| Recipe | Read when |
|---|---|
| `routes/experiment-diagnostic.md` | Diagnostic lane: why does this happen or can we reproduce it |
| `routes/experiment-validation.md` | Validation lane: is the hypothesis true, which candidate is better, or is the algorithm valid |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Pre-registration, instrument, run, analysis, verdict/finding, workspace, and merge gates as in Procedure.
- Reviewer evidence check: frozen pre-registration commit, instrument RED/GREEN, candidate sanity, reproducible Run record, pre-registered analysis, no cherry-picked runs, and no product code.
- Budget: standalone validation 3 human touches (T-small 2), standalone diagnostic 0–1, child 0 unless the parent envelope changes; the child records `protocol_source: K<parent>`.

## Stop

- No production code or dependency change; a reusable instrument is promoted by a Feature child.
- No Bug fix; return the finding to the parent Bug.
- No algorithm formalization; the metric and protocol belong to this experiment's own pre-registration.
- No protocol edits after the run; a change is a new experiment.
- No merge of its own branch when it has a parent.
- No self-acceptance; the client gives the validation verdict.
- Never self-accept.
