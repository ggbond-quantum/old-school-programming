---
id: prd-2026-12-06-old-school-programming-features
type: prd
version: 0.1.2
applies_to: 0.4.2
---

# Features

> Up: [index.md](index.md) · Skeleton distilled from SAD 01 (requirements overview); no invented content — fill in place.

## Feature list

Seed list from SAD 01 — the seven user-facing workflows route the seven work
types (`osp-workflow` is the shared core). Give each feature a stable id (F1,
F2, ...) and a one-line value statement.

| Feature | Work type | Primary document | Human role |
|---|---|---|---|
| F1 — One-bundle plugin installation across coding agents | Feature (installation) | Spec `docs/specs/2026-12-07-plugin-installation.md` | product owner + acceptor |
| <feature> | Architecture | ADR (+ SAD views) | owner + acceptor |
| <feature> | Algorithm | Algorithm Note | owner + acceptor |
| <feature> | Feature | Spec | requirement owner + acceptor |
| <feature> | Bug | Bug Spec (or `.osp/plan.md` for T-small) | problem reporter + acceptor |
| <feature> | Refactor | Refactor Spec | goal owner + acceptor |
| <feature> | Experiment | Spec with pre-registration | metric definer + verdict acceptor |
| <feature> | MVP | Parent Spec (+ PRD / SAD / TRD / ADR) | product owner + acceptor |

## Per-feature description and flow

### F1 — One-bundle plugin installation across coding agents

A user installs OSP once per coding agent, directly from this repository, at
user or project scope. The whole repository is the plugin bundle: skills,
scripts, templates, and hooks share one version. Skills resolve runtime assets
against the bundle root, so installation does not depend on the project being a
clone of OSP. Hosts with native plugin hooks receive hooks from the bundle;
other hosts receive a project hook configuration from `osp_install.py`.
Installing never requires an official marketplace listing.

## Revision history

| Version | Date | Change summary | Source |
|---|---|---|---|
| 0.1.2 | 2026-12-07 | Adds F1, one-bundle plugin installation | Spec 2026-12-07-plugin-installation (K74) |
| 0.1.1 | 2026-12-06 | Adds the seventh MVP workflow to the feature list | ADR 2026-12-06-mvp-as-seventh-workflow |
| 0.1.0 | 2026-12-06 | Skeleton created from SAD 01/03/04 | ADR 2026-12-05-document-management-system |
