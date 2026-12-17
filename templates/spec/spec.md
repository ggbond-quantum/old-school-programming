---
id: spec-<yyyy-mm-dd>-<title-slug>
type: spec
work_item: <K<n>>
status: draft
supersedes: null
owner: <role-id>
created: <yyyy-mm-dd>
# Optional slice keys (slice Spec / osp-tickets skeleton only; work_item
# stays the item K; see skills/osp-tickets/SKILL.md):
# slice_of: <K<n>>
# size: <T-small | T-medium>
# covers: <item criterion / ADR / SAD view IDs>
# verify: <observable evidence or verification command>
# blocked_by: <sibling spec ids>
# item_branch: <feat/K<n>-<slug>>
---

<!--
Template: Spec | Word budget: aim <= 400 words.
Naming: docs/specs/<yyyy-mm-dd>-<title>.md.
Evidence-gate contract: the ACTIVE spec's acceptance criteria are the durable source of truth;
.osp/plan.md mirrors or cites them while the task runs (the Stop hook reads .osp/plan.md only).
-->

# Spec: <title>

- Date: <yyyy-mm-dd>
- Status: draft | active | satisfied
- traces_to: PRD <docs/prd/...> (required for T-large; optional otherwise)
- Tech refs: SAD <docs/sad/...> + change TRD <docs/trd/<yyyy-mm-dd>-<change>.md> (engineers must honor both)

## Background

<2-4 sentences: what requirement this spec pins down.>

## Acceptance criteria

- [ ] <checkable criterion — with the observable evidence that proves it>
- [ ] <checkable criterion>
- [ ] <checkable criterion>

## UI design

<!-- Optional: delete when the work item has no user-facing interface,
game-engine operation, game-asset management, or 3D modeling. Fill only from
confirmed osp-problem-definition details. -->

<Confirmed UI design details: screens and states, interactions and revert
paths, visual direction, accessibility, engine/asset budgets, and UI
acceptance evidence.>

## Write-back check

After all criteria pass, close the loop before declaring done:

- [ ] New architectural decision made? → write an ADR first (docs/adr/), then update the SAD
- [ ] Architecture changed? → update the affected SAD views (docs/sad/) and the decision log
- [ ] Non-trivial technical requirements? → add a change TRD (docs/trd/<date>-<change>.md)
- [ ] Project structure changed? → refresh the digest: `python scripts/osp_init.py`
