---
id: spec-2026-12-08-default-direct
type: spec
work_item: K87
status: satisfied
supersedes: spec-2026-12-08-direct-client-qa (default only)
owner: r-analyst
created: 2026-12-08
size: T-small
traces_to: adr-2026-12-08-direct-client-qa (amendment)
---

# Spec: Default Client Interaction to Direct

> **Superseded in part (2026-12-12, K108):** `relay`/`direct` interaction modes are removed; OSP now uses the Orca adapter as the only multi-agent transport. This document is kept as historical context.

> Amended 2026-12-09 by [K93 Spec](2026-12-09-pm-front-relay.md): in `relay` the
> presenter is the front role (PM), not the AM.

## Background

K86 introduced `client_interaction: relay|direct` with `relay` as the default.
The client's primary runtime is a multi-agent host (Orca), where every role bot
has its own channel; the common case should not need an explicit switch.
`relay` remains the single-agent mode and the labeled fallback.

## Change

- `skills/osp-workflow/protocol.md`: the default becomes `direct`; a single Q&A
  surface sets `relay` at triage.
- `skills/osp-grill/SKILL.md`, `skills/osp-problem-definition/SKILL.md`,
  `skills/osp-attention/SKILL.md`: read the mode with `direct` as the default.
- `skills/osp-triage/SKILL.md`: record the mode; default `direct`; one Q&A
  surface → `relay`, a channel per role → `direct`.
- `docs/adr/2026-12-08-direct-client-qa.md`: amendment records the default
  flip and keeps `relay` as the single-agent/fallback mode.
- `docs/sad/12_glossary.md`: the glossary default becomes `direct`.
- `docs/specs/2026-12-08-direct-client-qa.md`: a one-line amendment note points
  here; its historical record is otherwise unchanged.

## Acceptance criteria

- [x] No contract text still says the default is `relay`; the skills, ADR, and SAD say `direct`.
- [x] `osp-triage` states both host mappings with `direct` as the default.
- [x] The labeled proxy fallback is unchanged.
- [x] The full suite passes.

## Test plan

- `Grep` for `default \`relay\`` across `skills/`, `docs/adr/`, and `docs/sad/`.
- `uv run pytest -q`.
- `python scripts/osp_docs_index.py rebuild` and `check`.
- `python scripts/osp_sad_check.py`.

## Evidence

- `Grep` for `default \`relay\`` in `skills/`, `docs/adr/`, `docs/sad/`, and
  this Spec: no matches.
- Full suite: 353 passed, 2 skipped.
- Docs index and SAD check pass after the rebuild.

## Out of scope

- Attention budgets, role duties, or the transport implementation.
- A new mode or a new fallback rule.
