---
id: prd-2026-12-06-old-school-programming-user-flows
type: prd
version: 0.1.1
applies_to: 0.3.2
---

# User flows

> Up: [index.md](index.md) · Skeleton distilled from SAD 03 (people and roles); no invented content — fill in place.

## Personas

Seed list from SAD 03 — the human client, the Account Manager, the specialists
(pm, r-analyst, architect, algo-designer, ux, b-analyst, builder), the workers
(engineer, reviewer), and the maintainer. Describe each persona's goal and
attention budget in product terms.

## Scenarios and flows

### F1 — Installing OSP as one plugin

1. The user picks a coding agent and a scope the host supports: **user**
   (machine-wide), or **project** (this repository) where the host offers it.
   If the host has no project-level install, user scope is the only option.
2. The user runs that host's native install command from this repository. No
   official marketplace listing is needed.
3. In the project, the user runs `/osp-init`. It records and validates
   `osp_root` in `.osp/install.json`, writes project state, and activates the
   project hooks. On skill-only hosts it also materializes the bundle into
   `.osp/home/`.
4. Hooks come from the plugin where the host supports plugin hooks; otherwise
   `osp_install.py` writes the host's project hook configuration. Git hooks
   block a bad commit in every case.
5. If a legacy Trae/Claude plugin copy exists, the installer reports it and
   lists the paths. Removal happens only with `--remove-legacy-plugin` and an
   explicit confirmation.

Human attention: choosing the scope and approving legacy removal. Installation
never starts a server, database, console, or terminal CLI.

## Prototype notes

<Links to prototypes or mockups, or "none".>

## Revision history

| Version | Date | Change summary | Source |
|---|---|---|---|
| 0.1.1 | 2026-12-07 | Adds the F1 one-bundle plugin installation flow | Spec 2026-12-07-plugin-installation (K74) |
| 0.1.0 | 2026-12-06 | Skeleton created from SAD 01/03/04 | ADR 2026-12-05-document-management-system |
