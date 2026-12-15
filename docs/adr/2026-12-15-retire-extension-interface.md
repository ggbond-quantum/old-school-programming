---
id: adr-2026-12-15-retire-extension-interface
type: adr
work_item: K124
status: accepted
supersedes: adr-2026-12-10-osp-extension-interface
owner: am
created: 2026-12-15
---

# ADR: Retire the declarative extension interface

- Date: 2026-12-15
- Status: accepted

## Context

The extension interface reserved a declarative registry
(`.osp/extensions.json`) so a future software-engineering discipline could add
checks and document sections to existing stages without a new work type. It
shipped as a contract, a 222-line stdlib validator, two templates, a committed
empty registry, a protocol step, and a 153-line test file.

Nothing uses it. The registry is empty, no work item ever enabled an id, and
`osp_init.py` neither creates the registry nor records the `Extensions:` line,
so an installed project cannot opt in without hand-writing both. The protocol
step asks every work item to read a file that usually does not exist, and the
SAD carries a section for a mechanism with zero users. The interface also has no
enforcement path outside the validator: no hook, no route, no skill reads the
applied checks.

## Decision

1. Delete the whole extension interface: the contract
   `skills/osp-workflow/osp-extension.md`, `scripts/osp_extension.py`,
   `templates/extension/`, `.osp/extensions.json`, and its tests.
2. Remove the protocol step `0c`, the `Extensions` field in the session
   checklist, and the "Extension interface" section of `protocol.md`.
3. Remove the contract from the `skills/osp-workflow/` owner index, the SAD
   crosscutting view, and the docs overview.
4. A future discipline is a normal Feature, Refactor, or Architecture item, or
   an external skill; it does not re-introduce a registry without a new ADR.

## Plain-language summary (mandatory, <= 150 words)

We built a way for future engineering disciplines to attach extra checklist
items and document sections to the existing workflows. It was never used: the
registry stayed empty, the installer never created it, and no route ever read
the checks. Keeping it costs a contract, a validator, templates, and tests that
must be maintained and explained. This decision removes the mechanism and the
step that asked every work item to look for it. Nothing that ran stops running;
if a discipline is needed later, it is an ordinary Feature or Architecture item,
or an external skill. Re-adding a registry requires a new decision.

## Alternatives considered

- **Keep the contract and drop only the protocol step** — rejected: an unused
  contract with no reader is worse than no contract.
- **Wire it into `osp-init` and a route** — rejected: no client need exists,
  and enforcement would add a second gate path for a feature nobody uses.
- **Keep the validator as a standalone tool** — rejected: a schema with no
  consumers is dead code.

## Consequences

- Positive: ~530 lines of contract, code, templates, and tests removed; the
  session checklist and protocol step shrink; the SAD no longer documents an
  unused mechanism.
- Negative: a future discipline must use an existing work type or a skill
  instead of a declarative registry; that is the intended path.
- Follow-ups: the SAD decision log marks the 2026-12-10 extension decision as
  superseded; the K98 board row stays as history.
