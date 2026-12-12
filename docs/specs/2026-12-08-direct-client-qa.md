---
id: spec-2026-12-08-direct-client-qa
type: spec
work_item: K86
status: satisfied
supersedes: spec-2026-12-07-framing-gate-card-fix (partial: the AM-presents rule)
owner: r-analyst
created: 2026-12-08
size: T-medium
traces_to: adr-2026-12-08-direct-client-qa
---

# Spec: Direct Client Q&A by the Owning Role

> **Superseded in part (2026-12-12, K108):** `relay`/`direct` interaction modes are removed; OSP now uses the Orca adapter as the only multi-agent transport. This document is kept as historical context.

> Amended 2026-12-08 by [K87 Spec](2026-12-08-default-direct.md): the default
> mode is now `direct`; `relay` remains the single-agent and fallback mode.
>
> Amended 2026-12-09 by [K93 Spec](2026-12-09-pm-front-relay.md): in `relay` the
> presenter is the front role (PM), not always the AM.

- Date: 2026-12-08
- Status: draft
- Decision: [ADR direct/relay](../adr/2026-12-08-direct-client-qa.md)
- Size history: `T-small -> T-medium @ product-definition (doc-only contract
  change; the >10 file footprint is skill/role/SAD text, no product code,
  schema, migration, or dependency)`

## Background

Every client-facing question is currently presented by the AM. In a multi-agent
desktop such as Orca, each role bot has its own Home with a **Needs you** queue
and its own chat, so the relay adds a hop and keeps the AM away from scheduling.
The single-agent host has one structured Q&A surface and cannot give a
dispatched subagent that surface, so the relay remains necessary there.

The change introduces two explicit modes, records the mode in the session
checklist, and moves question ownership to the specialist while keeping intake,
dispatch, slot scheduling, and merge/accept with the AM.

## Changes

| File | Change |
|---|---|
| `skills/osp-workflow/protocol.md` | Add a **Client interaction modes** section: `client_interaction: relay\|direct` in `.osp/plan.md` (default `relay`), the scope, the per-mode presenter, the fallback, and the file-truth write-back. Narrow "AM is the single persona and the only router" to external triggers and intake; a worker may own its domain channel in direct mode. |
| `skills/osp-grill/SKILL.md` | Add a **Presentation mode** section. Direct: the owning role presents in its own channel, invokes the card there, writes the ticket and the answer. Relay: the role prepares, the AM presents verbatim with requester attribution, and returns the raw answer. No silent fallback; a proxy presentation is labeled. |
| `skills/osp-problem-definition/SKILL.md` | Step 3 becomes mode-aware: direct = r-analyst presents; relay = r-analyst prepares, AM presents. Replace "the card belongs to the AM" with "the card belongs to the owning role; the AM is transport in relay". |
| `roles/r-analyst/SKILL.md`, `roles/r-analyst/role.toml` | Direct: ask the client yourself. Relay: prepare the round for the AM to present verbatim. Checklist and menu prompt become mode-aware. |
| `roles/ux-designer/SKILL.md`, `roles/architect/SKILL.md`, `roles/algo-designer/SKILL.md` | Each owner states the mode-aware client interaction and its own ticket events; the algo-designer metric step stops asking the AM to open the ticket. |
| `roles/am/SKILL.md` | State the AM is the scheduler/router and not the default presenter. Framing step: route to the specialist; present verbatim only in relay or fallback. Add a prohibition on rewriting a specialist's question. |
| `skills/osp-attention/SKILL.md` | Inbox is append-only with **one writer per ticket id** (the requester writes `opened`/`answered`/`superseded`); the AM writes `reserved`/`released`/`expired` scheduling events and the digest. Add `presented_by` and `proxy` to the ticket schema. The AM still owns slots and checkpoints. |
| `skills/osp-dispatch/SKILL.md` | "No client contact from a worker" becomes mode-dependent: direct mode lets a worker present its own domain questions in its bot Home/chat and requires file write-back; relay keeps the prohibition. |
| `skills/osp-merge/SKILL.md` | "AM is the only writer" becomes "the AM writes its own merge ticket"; merge tickets stay AM-owned. |
| `skills/osp-triage/SKILL.md` | Record `client_interaction` in `.osp/plan.md` at triage; default `relay`. |
| `skills/osp-feature/routes/feature-agile.md`, `feature-architecture.md` | Presentation note and AM checklist become mode-aware: the owner presents in direct, the AM presents verbatim and labels the proxy in relay. |
| `docs/sad/06_runtime_view.md`, `docs/sad/12_glossary.md`, `docs/sad/index.md` | Update the inbox-writer and single-persona statements; the checkpoint definition names the presenter; add a history row. |
| `docs/specs/2026-12-07-framing-gate-card-fix.md` | Add a one-line note that its AM-presents rule is superseded by the mode contract (relay/fallback). |

## Acceptance criteria

- [x] `protocol.md` defines `client_interaction: relay|direct`, default `relay`, the specialist scope, the AM's retained duties, and the file-truth write-back.
- [x] `osp-grill` has an explicit presentation-mode contract: direct = the owner presents; relay = the AM presents verbatim with requester attribution; no silent fallback.
- [x] `osp-problem-definition` Step 3, `roles/r-analyst/SKILL.md`, and `roles/r-analyst/role.toml` are mode-aware.
- [x] `roles/ux-designer`, `roles/architect`, and `roles/algo-designer` state the mode-aware client interaction; the algo-designer no longer asks the AM to open its ticket.
- [x] `osp-attention` defines one writer per ticket id, the AM scheduling events, and the `presented_by` / `proxy` fields.
- [x] `osp-dispatch` permits direct worker-to-client questions only under `client_interaction: direct`; relay keeps the prohibition.
- [x] `osp-triage` records the mode in `.osp/plan.md`.
- [x] `roles/am/SKILL.md` states the AM is the scheduler/router, not the default presenter, and forbids rewriting a specialist's question.
- [x] Both Feature routes and their AM checklists are mode-aware.
- [x] SAD 06/12 and the SAD index record the new contract; the docs index is rebuilt.
- [x] The full suite passes.

## Test plan

- `Grep` the changed files for `client_interaction`, `direct`, `relay`, `presented_by`, `proxy`.
- `uv run pytest -q`.
- `python scripts/osp_docs_index.py rebuild` and `check`.
- `python scripts/osp_sad_check.py` only if the SAD version pair moves.

## Evidence

- Targeted routing/package tests: 28 passed.
- Full suite: 353 passed, 2 skipped.
- Docs index: 185 entries, OK.
- `osp_sad_check.py`: 15 files, version 0.3.2, OK.
- Mode recorded for this session: `.osp/plan.md` `client_interaction: relay`.
- Source: Orca bot Home **Needs you** (`https://orca.org.cn/docs/bots`) confirmed
  as the direct channel.

## Out of scope

- Orca API or automation code; a native Orca item bridge.
- A new script or a new inbox writer implementation.
- PRD rewrites and changes to the attention budgets or the size rubric.
- The deferred T-large review details.
