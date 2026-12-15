---
id: adr-2026-12-10-osp-extension-interface
type: adr
status: superseded
date: 2026-12-10
owner: pm
---

# ADR: OSP extension interface for software-engineering disciplines

> **Superseded 2026-12-15 (K124):** the extension interface is retired — see
> [ADR 2026-12-15 retire extension interface](2026-12-15-retire-extension-interface.md).

## Context

Task 5 of `docs/intent/new_structure.md`: OSP must leave interfaces for future
software-engineering disciplines (system analysis, architecture design, testing,
operations) without implementing them now. Today the seven workflows are fixed
Markdown routes, `skills/` has no registry, and no validator can tell whether a
discipline is declared correctly. Adding a discipline by editing every route
would couple the core to each method and inflate the workflow count.

## Decision

1. **Declarative registry.** `.osp/extensions.json` (schema version 1) lists
   extensions. Each entry declares `id`, `title`, `stages`, and `enforcement`,
   plus optional `checks`, `documents`, `skill`, and `notes`. There is no
   executable hook and no new dependency.
2. **Cross-cutting layer.** The seven workflows consult the registry at stage
   boundaries; there is no eighth work type. Allowed stages are `framing`,
   `specify`, `architecture`, `execute`, `review`, `accept`, and `close`.
3. **Opt-in per work item.** `.osp/plan.md` carries one `- Extensions: <id>, ...`
   line (`none` by default). Only enabled entries apply. `enforcement:
   required` becomes blocking only after the client enables it; `advisory`
   entries add checklist items without blocking.
4. **Skills attach, not execute.** An extension may name a `SKILL.md`; the stage
   loads it as a discipline reference. The registry never runs scripts.
5. **One validator.** `scripts/osp_extension.py check` validates the schema, the
   stage and enforcement enums, unique ids, skill existence, and the enabled
   ids in `.osp/plan.md`; `list` prints the registry. Standard library only.
6. **Location.** Extension skills live at `skills/ext-<id>/SKILL.md`; the
   registry may point at any repository-relative `SKILL.md`. Templates live in
   `templates/extension/`.

## Consequences

- A future discipline is added by registry data plus a skill, with no edit to
  the seven route cores.
- The core stays declarative and auditable; invalid registries fail `check`.
- Registering an extension does not enforce it; the client remains in control.
- There is no script execution, so a discipline that needs automation must
  still go through a normal Feature/Refactor item.
- The registry is capacity-limited by review: checks and document requirements
  add ceremony, so an extension must justify each entry.

## Alternatives rejected

- **Doc-only convention** — no machine check, drift is silent.
- **Executable hooks** — arbitrary script execution at stages; security and
  reproducibility cost exceeds the current need.
- **Eighth `discipline` workflow** — multiplies routes and ceremony for a
  capability that is cross-cutting.
- **Mandatory on registration** — removes the client's opt-in control and
  conflicts with "reserve the interface first".

## Plain-language summary

OSP will keep a list of optional process extensions in one JSON file. Each
extension says which workflow stages it applies to, which checklist items it
adds, which document sections it expects, and which skill file explains it. A
small validator checks the list. A work item uses an extension only when the
client names it in the plan; otherwise the extension is just listed. Extensions
cannot run code and do not create a new work type, so OSP can adopt methods like
UML analysis or testing discipline later without changing the seven existing
workflows.

## Links

- Intent: `docs/intent/new_structure.md` (task 5)
- Spec: `docs/specs/2026-12-10-osp-extension-interface.md`
- Informed by: K84 (skill surface), K95 (three-lead workflow), K96 (optional
  capability posture)
