---
name: osp-experiment
description: '[Testing & quality] Run an Experiment work item: diagnostic reproduction or pre-registered validation that produces evidence. Not for features, bugs, or algorithm formalization.'
---

# OSP Experiment

Run an Experiment work item: diagnostic reproduction or pre-registered validation that produces evidence.

## Trigger

- Run an Experiment work item: diagnostic reproduction or pre-registered validation that produces evidence
- Not for features, bugs, or algorithm formalization.

## Modes

| Mode | Reference |
|---|---|
| full | `references/osp-experiment.md` |
| route: experiment-diagnostic | `routes/experiment-diagnostic.md` |
| route: experiment-validation | `routes/experiment-validation.md` |

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- The full contract (`references/osp-experiment.md`) is authoritative; its gates apply unchanged.

## Stop

- Stop at the boundary defined in `references/osp-experiment.md`; never self-accept.

## References

- Full contract: `references/osp-experiment.md`
- Shared stage and gate contract: `../osp-workflow/protocol.md`
- route: experiment-diagnostic: `routes/experiment-diagnostic.md`
- route: experiment-validation: `routes/experiment-validation.md`
