---
id: adr-2026-12-12-orca-only-adapter
type: adr
work_item: K108
status: accepted
supersedes: null
owner: client
created: 2026-12-12
---

# ADR: Remove the direct/relay modes and keep Orca as the only multi-agent adapter

> **Fallback clause superseded 2026-12-16 (K126):** the no-Orca sequential
> execution path is removed; Orca unavailability is reported and the item
> blocks — see
> [ADR 2026-12-16 Orca-only transport](2026-12-16-orca-only-transport.md).
> The mode removal and role decisions stand.

- Date: 2026-12-12
- Status: accepted (client decision)
- Reverses: the `direct`/`relay` interaction-mode parts of [ADR 2026-12-08 direct client Q&A](2026-12-08-direct-client-qa.md), [ADR 2026-12-09 PM front relay](2026-12-09-pm-front-relay.md), and the mode split they introduced. Every other decision stands.

## Context

- `client_interaction: direct|relay` branches appear across the protocol, triage,
  dispatch, attention, feature/bug routes, the PR merge gate, and the PM/AM
  roles. Relay duplicates the router role inside the PM and adds L0 briefs that
  only exist for single-agent operation.
- Orca is the only multi-agent tool OSP targets. The modes do not map to any
  other host and force every skill to explain two paths.
- The client wants one path: the host agent runs the workflow; when Orca is
  available, OSP uses Orca for placement, handoffs, events, and triggers; when
  it is not, the same chain runs in one host session with no mode label.

## Decision

1. Delete `client_interaction` and the `direct`/`relay` mode vocabulary from
   the active surface. No replacement mode value is introduced.
2. Add `skills/osp-workflow/orca-adapter.md` as the only multi-agent adapter
   contract: placement, handoffs, events/triggers, presentation, and
   prohibitions. Orca is the only implementation; there is no generic adapter
   layer yet.
3. The AM is always the router; the PM is always the worker lead and never
   duplicates the router. The decision leads and specialists keep their current
   duties.
4. Delete the relay-specific tests and rules; add adapter regression tests.
5. Keep historical ADRs, Specs, and research notes, but add a superseded note
   pointing at this decision.

## Consequences

- One path to read and test; no mode split in the PM, dispatch, or attention.
- Orca remains the only tested multi-agent transport. A future tool needs a new
  adapter contract, not a mode.
- Historical documents that describe relay/direct remain as context with a
  superseded note; they are not rewritten.
