# Plan: Lightweight kanban (cross-session task pool)

- Date: 2026-10-23
- Status: active
- Related: Spec docs/specs/2026-10-23-lightweight-kanban.md; blueprint docs/intent/multi-agent-workflow.md (team_status.md 模式); ADR 2026-10-23-kanban-board.md (to come)

## Goal

Deliver the Phase 4 file-based kanban as a cross-session task pool per the four user-confirmed decisions: single `.osp/kanban.md` table, `/osp-board` command + `/osp-workflow` wiring, done moves hard-gated on the row's Spec criteria.

## Scope

- In: `scripts/osp_board.py` (add/move/list), `evals/test_osp_board.py`, `/osp-board` command (canonical + .trae), osp-workflow wiring edits (both copies), ADR (gate placement + durability), docs/README + root README, state.md Current-task mirror text.
- Out: Stop-hook changes (gate extension deferred — recorded in the ADR as the Phase 5 upgrade path), multi-agent claiming/custody (Phase 5), UI panel, JSON storage, dsh deployment.

## Steps (TDD — red before green, one slice at a time)

1. Pre-register Plan + Spec + session checklist — evidence: these docs
2. Slice: parse/render round-trip — evidence: round-trip test green
3. Slice: add (id increment, empty refusal) — evidence: test green
4. Slice: move + done-gate (REFUSED on unchecked Spec; free otherwise) — evidence: test green
5. Slice: list + CLI e2e (normal + empty/missing file) — evidence: tests green
6. Command ×2 + workflow wiring ×2 + ADR + docs integration — evidence: files exist, suites green
7. Dogfood: this task rides its own board through doing → done; the gate proves itself — evidence: K1 row transitions
8. Write-back: digest refresh, commit in English — evidence: clean tree

## Completion criteria

Mirrored into `.osp/plan.md`; the durable list lives in the Spec.

## Risks

- Hand-editing the file bypasses the done-gate → command rule "never hand-edit statuses" + ADR records the accepted L0 boundary (Stop-hook extension deferred)
- Table cells containing pipes → escaped on render (established convention)
- Single-writer assumption → single-user at L0; mycelium-style custody leases arrive with Phase 5

## Refs

- Spec: docs/specs/2026-10-23-lightweight-kanban.md
