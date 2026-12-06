---
type: prd
version: 0.1.1
applies_to: 0.3.1
---

# Features

> Up: [index.md](index.md) · Skeleton distilled from SAD 01 (requirements overview); no invented content — fill in place.

## Feature list

Seed list from SAD 01 — the seven user-facing workflows route the seven work
types (`osp-workflow` is the shared core). Give each feature a stable id (F1,
F2, ...) and a one-line value statement.

| Feature | Work type | Primary document | Human role |
|---|---|---|---|
| <feature> | Architecture | ADR (+ SAD views) | owner + acceptor |
| <feature> | Algorithm | Algorithm Note | owner + acceptor |
| <feature> | Feature | Spec | requirement owner + acceptor |
| <feature> | Bug | Bug Spec (or `.osp/plan.md` for T-small) | problem reporter + acceptor |
| <feature> | Refactor | Refactor Spec | goal owner + acceptor |
| <feature> | Experiment | Spec with pre-registration | metric definer + verdict acceptor |
| <feature> | MVP | Parent Spec (+ PRD / SAD / TRD / ADR) | product owner + acceptor |

## Per-feature description and flow

<For each feature: what it does, for whom, and the flow it follows. State
product behavior; architecture and lifecycles stay in the SAD.>

## Revision history

| Version | Date | Change summary | Source |
|---|---|---|---|
| 0.1.1 | 2026-12-06 | Adds the seventh MVP workflow to the feature list | ADR 2026-12-06-mvp-as-seventh-workflow |
| 0.1.0 | 2026-12-06 | Skeleton created from SAD 01/03/04 | ADR 2026-12-05-document-management-system |
