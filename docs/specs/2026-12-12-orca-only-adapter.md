---
id: spec-2026-12-12-orca-only-adapter
type: spec
work_item: K108
status: satisfied
supersedes: null
owner: am
created: 2026-12-12
---

# Feature Spec: Remove relay/direct and keep Orca as the only multi-agent adapter

- Date: 2026-12-12
- Status: satisfied
- Related ADR: [ADR 2026-12-12](../adr/2026-12-12-orca-only-adapter.md).

## Goal

Delete the `client_interaction` field and the `direct`/`relay` interaction
modes from the active surface. Keep one path: the AM routes, the PM leads the
delivery, and Orca is the only multi-agent adapter. Historical documents keep
their content but gain a superseded note.

## Acceptance criteria

- [x] No active skill, role, rule, template, or script refers to
      `client_interaction`, `direct` mode, or `relay` mode; non-mode uses such
      as "direct execution" and "direct answer" are allowed.
- [x] `skills/osp-workflow/orca-adapter.md` defines placement, AM -> PM and
      PM -> specialist handoffs, events/triggers, presentation, and
      prohibitions; `skills/osp-workflow/README.md` lists it.
- [x] The AM is the only router; the PM has no relay-router section or L0 brief
      requirement. When Orca is unavailable, the host runs the stage directly
      without a mode label.
- [x] `tests/test_osp_pm_mode_split.py` and
      `tests/test_osp_am_direct_bot_handoff.py` are deleted; a new
      `tests/test_osp_orca_adapter.py` pins the adapter and the absence of the
      modes.
- [x] SAD 05/06/09, the glossary, and the docs guide describe the Orca adapter
      and the K108 decision; the board row is done.
- [x] Historical ADRs, Specs, and research notes containing relay/direct gain a
      superseded note pointing at K108.
- [x] Full suite, docs index, and SAD check pass.

## Verification result (2026-12-12)

- `skills/osp-workflow/orca-adapter.md` is the only multi-agent adapter; the
  AM is the only router and the PM has one `## Delivery duties` flow with no
  relay-router section.
- The active surface no longer contains `client_interaction` or mode branches;
  only the explicit prohibitions in `protocol.md` and `orca-adapter.md`
  mention the removed field/modes.
- `tests/test_osp_pm_mode_split.py` and
  `tests/test_osp_am_direct_bot_handoff.py` are deleted;
  `tests/test_osp_orca_adapter.py` pins the adapter, the one-flow PM, and the
  historical superseded notes.
- 15 historical ADRs, Specs, and research notes carry the K108 superseded
  note; unrelated plugin/legacy documents were left untouched.
- Full suite: `431 passed, 2 skipped`; docs index `OK (213 entries)`; SAD
  `OK (15 files, 0.4.2)`.

## Out of scope

- A generic multi-tool adapter layer.
- Changing Orca commands or the Orca event schema.
- Rewriting historical document bodies.
