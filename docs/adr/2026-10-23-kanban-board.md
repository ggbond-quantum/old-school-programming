# ADR: Kanban as a durable, gated board (osp_board)

- Date: 2026-10-23
- Status: accepted

## Context

Phase 4's file-based kanban arrived via /osp-workflow. Four forks were confirmed at the intent-mining pause (2026-10-23): cross-session task pool (plan.md keeps the session-checklist role; state.md's Current task mirrors the doing row); single-file storage; command + workflow wiring (no hook changes); a hard done-gate. Two decisions traded real alternatives and are frozen here.

## Decision

1. **Durability**: `.osp/kanban.md` is a committed record (contract.md precedent), not gitignored runtime like plan.md/state.md — task history is the point of a cross-session pool and must survive clones and sessions.
2. **Gate placement**: the done-gate lives in the mutation API (`osp_board.py move`) — criteria are validated before the file changes. A hand-edit bypass exists (editing the file directly); accepted at L0 with the command-level rule "never hand-edit statuses".

## Alternatives considered

- **Stop-hook gate** (like the evidence gate on plan.md) — why not chosen: it fires after the change (repair, not prevention) and couples board semantics into osp_hook; remains the Phase 5 upgrade path if hand-edit bypasses become a real problem.
- **JSON store + derived view** — why not chosen: breaks files-as-truth and human editability; the single md table is diff-friendly and directly readable.
- **Per-task files** (mycelium-style) — why not chosen: heavier directory protocol, premature before multi-agent; Phase 5 custody leases are the named upgrade.

## Consequences

- Positive: "done" on the board is evidence-checked at the moment of the move; the board survives sessions; zero hook surface; gate refusals are self-explaining (missing items listed).
- Negative / costs: hand-edit bypass accepted at L0; rows with an empty spec column move to done freely (deliberate — the gate only guards what it can verify).
- Follow-ups: Phase 5 may add custody/claiming semantics and a Stop-hook consistency check for hand-edited rows.
