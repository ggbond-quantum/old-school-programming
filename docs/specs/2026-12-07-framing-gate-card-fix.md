---
id: spec-2026-12-07-framing-gate-card-fix
type: spec
work_item: K83
status: satisfied
supersedes: null
owner: am
created: 2026-12-07
---

# Spec: Framing Gate Q&A Card Fix

> **Superseded in part (2026-12-12, K108):** `relay`/`direct` interaction modes are removed; OSP now uses the Orca adapter as the only multi-agent transport. This document is kept as historical context.

> Superseded in part by [ADR 2026-12-08](../adr/2026-12-08-direct-client-qa.md):
> the AM-presents rule becomes `relay` mode and the labeled fallback.

## Problem

The Feature framing gate prints questions in chat but does not invoke the host
structured Q&A box. The client sees text questions instead of a card.

## Cause

1. `osp-grill` describes the card fields but never commands the agent to invoke
   the structured question capability; the fallback is permissive.
2. `osp-problem-definition` assigns the grill to the r-analyst, but the
   r-analyst role still says "ask all questions in one batched pause" and never
   points at `osp-grill`.
3. A subagent (r-analyst) generally lacks the host Q&A tool, and the skill
   silently falls back to chat instead of returning the round to the AM.

## Changes

1. `skills/osp-grill/SKILL.md`
   - Add an explicit **Invoke the card** rule: print the chat block, then call
     the host structured question capability; do not wait for free text while
     the capability exists.
   - Fallback only when the main agent has no such capability.
   - If the current context is a subagent without the tool, return the round to
     the AM; never silently fall back.
2. `skills/osp-problem-definition/SKILL.md`
   - Step 3: r-analyst prepares the round; the AM presents the card and records
     the answer.
   - Add a rule that the client-facing card belongs to the AM.
3. `roles/r-analyst/SKILL.md` and `roles/r-analyst/role.toml`
   - Replace "ask all questions in one batched pause" with "prepare one
     batched round via `osp-grill`; the AM presents the card".
4. `skills/osp-feature/routes/feature-agile.md` and
   `feature-architecture.md`
   - Note that the framing grill is presented by the AM, not the subagent.

## Acceptance criteria

- [x] `osp-grill` explicitly requires invoking the structured card when it is
      available.
- [x] The subagent rule returns the round to the AM instead of silently using
      chat.
- [x] `osp-problem-definition` separates "r-analyst prepares" from "AM
      presents".
- [x] The r-analyst role and menu no longer claim the batched-pause card.
- [x] Both Feature routes state that the AM presents the framing card.
- [x] The full suite passes.

## Test plan

- `uv run pytest -q tests/test_osp_routing.py tests/test_osp_package.py`
- `uv run pytest -q`
- Grep the changed files for "Invoke the card", "AM presents", and "subagent".

## Evidence

- `uv run pytest -q tests/test_osp_routing.py tests/test_osp_package.py`:
  28 passed.
- `uv run pytest -q`: 323 passed, 2 skipped.
- `python scripts/osp_docs_index.py check`: 180 entries, OK.
- Pre-existing stale version assertions in `tests/test_version_sources.py`
  (0.3.1 after the committed 0.3.2 release bump) were synced to 0.3.2 so the
  full suite could pass.

## Out of scope

- The implementation of the host Q&A tool.
- Other role packages or non-Feature routes.
