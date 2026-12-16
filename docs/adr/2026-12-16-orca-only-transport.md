---
id: adr-2026-12-16-orca-only-transport
type: adr
work_item: K126
status: accepted
supersedes: adr-2026-12-12-orca-only-adapter
owner: client
created: 2026-12-16
---

# ADR: Orca is the only execution transport; no L0 fallback

- Date: 2026-12-16
- Status: accepted (client decision)
- Supersedes: the no-Orca fallback clause of
  [ADR 2026-12-12 Orca-only adapter](2026-12-12-orca-only-adapter.md) ("when it
  is not, the same chain runs in one host session"). Every other part of that
  decision stands: no `direct`/`relay` modes, AM is the router, PM is the
  worker lead, one adapter contract (now inside
  `skills/osp-workflow/dispatch.md`).

## Context

K108 made Orca the only multi-agent adapter, but the active surface still
described two execution transports: L1 (Orca) and L0 (the same protocol run
sequentially in one host session). The SAD, the docs overview, the build/PR
references, the worklog contract, and `osp_events.recover` all carried the
dual-mode story, including an `--orca-unavailable` switch that wrote an L0
fallback decision into the worklog. The project targets Orca only; a second
transport doubles every rule and is never exercised.

The L0/L0.5/L1 labels in `osp_bootstrap.py`, `osp_init.py`, and the import-graph
history are a different vocabulary (analysis depth, not execution transport)
and are not touched by this decision.

## Decision

1. Orca is the only execution transport. When Orca is unavailable, the agent
   reports the blocker to the user and stops; the work item stays blocked.
   There is no sequential single-host fallback and no mode label.
2. Delete the L0/L1 execution-mode vocabulary from the active surface: the
   docs overview transport section, SAD views 01–07/10–12, the AM role,
   `osp-build` execution model, `osp-implement-spec`, the `osp-pr` PR-form
   table, the `osp-workflow` owner index, and the worklog contract.
3. `osp_events.recover` keeps only slot/session/orphan reconciliation: the
   `orca_unavailable` parameter, the `mode` result field, the L0 fallback
   worklog record, and the `--orca-unavailable` CLI flag are removed.
4. Historical ADRs, Specs, plans, worklogs, and board rows keep their L0/L1
   wording; they are not rewritten. The SAD 10 phase-milestone rows stay as
   history.

## Plain-language summary (mandatory, <= 150 words)

OSP used to describe two ways to run a work item: with Orca (L1), or without
it, where one agent runs the same steps in order (L0). The project only
supports Orca, so the second path was a promise we never test and every
document had to explain twice. This decision removes it: if Orca is not
available, the agent tells the user and stops instead of quietly switching to
a solo run. The recovery tool no longer records a fallback decision. Old
documents keep their wording as history. The L0/L1 names used for code-analysis
depth in the bootstrap tools are unrelated and stay.

## Alternatives considered

- **Keep sequential execution as an emergency path** — rejected: an untested
  second transport is a liability, and the client prefers an explicit stop.
- **Rename L0/L1 to blocked/orca** — rejected: with one transport there is
  nothing to label; the vocabulary is deleted, not renamed.

## Consequences

- One transport to document and test; Orca unavailability is a visible blocker
  instead of a silent degrade.
- `osp_events.recover` output loses the `mode` field; consumers read
  slots/refs/orphans only.
- The analysis-depth L0/L0.5/L1 vocabulary remains in bootstrap/init and may be
  renamed by a separate decision.
