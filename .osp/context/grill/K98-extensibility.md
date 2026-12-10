# K98 grill — extensibility interface

- Item: K98
- Tier: T-medium
- Round: 1 (framing) — answered via D8
- Presentation: relay — PM presented its own round (`presented_by: pm`, `proxy: false`)
- Touch: 1 of 5

## Problem statement (client-confirmed)

OSP must reserve a documented and checkable interface where future
software-engineering disciplines (system analysis, architecture design, testing,
operations) plug process rules into the existing seven workflows. The client
cannot yet specify those disciplines in full, so the interface must exist
without implementing them. The client confirmed a declarative registry, a
cross-cutting layer, opt-in activation per work item, stage checkpoints plus
document requirements, and the ability for an extension to attach its own skill
spec (for example, UML object-oriented analysis).

## Frontier census

| # | Category | Status | Evidence or answer | Owner |
|---|---|---|---|---|
| 1 | Problem and non-goals | client (D8) | Reserve the interface; do not implement the disciplines; no executable hooks; no new work type | pm |
| 2 | Evidence and impact | evidence | `skills/` is a flat skill tree with no registry; `skills/osp-workflow/protocol.md` has no extension contract; `scripts/` has no extension validator; the seven routes are fixed in `skills/osp-triage/SKILL.md`; intent `docs/intent/new_structure.md:115-118` | pm |
| 3 | Users and scenarios | client (D8) | The maintainer registers a discipline; the PM enables it per work item; the stage checklist loads its checks and skill | pm |
| 4 | Goal and success signal | client (D8) | A new discipline is added by registry data plus a skill, without editing any of the seven workflow cores; `osp_extension.py check` validates it | pm |
| 5 | Scope and affected modules | client (D8) | Stages: framing, specify, architecture, execute, review, accept, close; adds checks, document requirements, and an optional skill; touches `skills/osp-workflow`, `skills/osp-extension`, `scripts/`, `templates/extension/`, SAD, tests | pm |
| 6 | Environment and constraints | evidence | Markdown skills plus standard-library Python (`pyproject.toml`); no new dependency; repo 0.3.9; task 4 `.mode.json` not implemented | pm |
| 7 | Alternatives and prior attempts | client (D8) | Declarative registry chosen over doc-only convention and executable hooks; no prior extension attempt | pm |
| 8 | Assumptions and risks | client (D8) | Cross-cutting and opt-in; risk of over-engineering and stale registrations; assumption: declarative only, no execution | pm |

## Answers

| Q | Question | Options | Answer | Answer type | Rationale | Effect | Follow-up |
|---|---|---|---|---|---|---|---|
| Q1 | Interface form | declarative registry / doc-only / executable hooks | Declarative registry + schema + validator | client (D8) | Leaves a real contract without implementing discipline logic | `.osp/extensions.json` + `scripts/osp_extension.py check` | none |
| Q2 | Attachment points | checkpoints + documents / checkpoints only / + role | Checkpoints + document requirements + an optional extension skill, at framing/specify/architecture/execute/review/accept/close | client (D8) | Covers UML analysis, testing, operations without changing route cores | Registry declares `stages`, `checks`, `documents`, `skill` | none |
| Q3 | Work type | cross-cutting / eighth workflow / both | Cross-cutting layer | client (D8) | Avoids workflow-count growth | The seven routes query the registry; no new type | none |
| Q4 | Enforcement | opt-in / mandatory on register / reference only | Opt-in per work item | client (D8) | Preserves the "reserve now, implement later" intent | Enabled ids live in `.osp/plan.md`; unenabled entries are listed only | none |

## Recorded assumptions

- The enabled set is recorded as one `- Extensions: <id>, ...` line in
  `.osp/plan.md`; `none` is the default.
- Extension skills live at `skills/ext-<id>/SKILL.md`; the registry may instead
  point at any repository-relative `SKILL.md`.
- This item ships the interface, an empty registry, the validator, templates,
  and tests; it does not ship a UML, testing, or operations discipline.
- There are no executable hooks and no new work-item type.

## Round status

`answered` — all eight census rows are `client (D8)` or `evidence`; no blocking
frontier remains; the client confirmed the problem statement.
