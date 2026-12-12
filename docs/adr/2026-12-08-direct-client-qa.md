---
id: adr-2026-12-08-direct-client-qa
type: adr
work_item: K86
status: accepted
supersedes: null
owner: am
created: 2026-12-08
---

# ADR: Client Interaction Modes — Direct and Relay

> **Superseded in part (2026-12-12, K108):** `relay`/`direct` interaction modes are removed; OSP now uses the Orca adapter as the only multi-agent transport. This document is kept as historical context.

- Date: 2026-12-08
- Status: accepted (confirmed by the client in the framing rounds)
- Deciders: client, AM, r-analyst
- Related: K83 `docs/specs/2026-12-07-framing-gate-card-fix.md`; `skills/osp-grill/`; `skills/osp-attention/`; `skills/osp-workflow/protocol.md`; `skills/osp-dispatch/`; Orca bot Home / Needs you

## Context

Every client-facing question is presented by the AM. The specialist drafts, the
AM relays the question and the answer. In a single-agent host this is the only
surface that can show a structured Q&A card; dispatched subagents cannot. In a
multi-agent desktop such as Orca, each role bot has its own Home with a
**Needs you** queue where the client answers, and its own chat; the relay adds a
hop and keeps the AM in the conversation instead of scheduling.

The AM role already says "Conversation stays direct with the specialist; the AM
records only the structured conclusion", but the protocol and the grill still
encode "the AM is the single persona and the only router" and "the AM presents
the card". The client wants the specialist to ask directly in multi-agent
runtimes and the AM to focus on intake, dispatch, scheduling, and merge/accept.

## Decision

1. **Two modes.** `client_interaction: relay|direct` in `.osp/plan.md`; the AM
   sets it at triage; default `direct` (the common multi-agent host); a
   single-agent host sets `relay`.
2. **Scope.** All specialist client-facing stages: requirements (r-analyst,
   ux-designer, pm, b-analyst), architecture decisions (architect), algorithm
   protocol (algo-designer). The AM keeps intake, dispatch, slot scheduling, and
   merge/accept.
3. **`direct` (multi-agent, e.g. Orca).** The owning role presents its question
   in its own bot Home **Needs you** item (or its chat when no Needs-you surface
   exists). The client answers there. The role records the answer in the note
   and worklog, writes its own ticket events, and returns a digest to the AM.
   The AM does not relay.
4. **`relay` (single agent).** The owning role prepares the round; the AM
   presents it verbatim through the host Q&A card, attributes the requester, and
   returns the raw answer to the role. The AM may not rewrite, reorder, or add
   options.
5. **Attention ledger.** One writer per ticket id: the asking role writes
   `opened` / `answered` / `superseded`; the AM writes `reserved` / `released` /
   `expired` scheduling events and the checkpoint digest. The ticket records
   `presented_by` and `proxy`.
6. **Fallback.** When the owner cannot present (the transport lacks a per-role
   channel), the AM presents verbatim and marks `proxy: true`; never silent,
   never rewritten.
7. **Budget.** The role asks autonomously within the item's attention budget and
   an active slot; the AM reserves/releases slots and resolves conflicts.

## Consequences

- The K83 "AM presents" rule becomes relay mode and the fallback, not the
  universal rule; K83's Spec is superseded on that point.
- The protocol's "AM is the single persona and the only router" narrows to
  external triggers and intake; the owning role is the persona for its domain
  questions.
- `osp-dispatch` "no client contact from a worker" becomes mode-dependent;
  direct mode requires the role's own bot Home/chat and file write-back.
- The inbox becomes multi-writer by ticket ownership; append-only plus one
  writer per id keeps it conflict-free.
- Single-agent runs keep one Q&A surface; the relay path does not regress.
- The AM's checkpoint digest remains the batch view and lists who presents each
  open ticket.

## Amendment 2026-12-08 — default mode

The client's primary runtime is a multi-agent host, so the default is `direct`.
`relay` remains the single-agent mode and the labeled fallback; no other
decision changes.

## Amendment 2026-12-09 — relay presenter

The relay presenter is the front role, not always the AM. In `relay` the front
role is PM: PM presents its own round (`proxy: false`) and relays a non-front
role's prepared round verbatim (`presented_by: pm`, `proxy: true`). See
[ADR 2026-12-09](2026-12-09-pm-front-relay.md).
