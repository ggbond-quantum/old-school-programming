# Spec: Lightweight kanban (cross-session task pool)

- Date: 2026-10-23
- Status: satisfied
- traces_to: user directive 2026-10-23 ("构建轻量看板，遵循 /osp-workflow") — four forks confirmed at the intent-mining pause (pool / single file / command+wiring / hard gate); blueprint docs/intent/multi-agent-workflow.md; roadmap Phase 4
- Tech refs: docs/README.md (size tiers); evidence-gate philosophy (osp_hook); contract.md durability precedent

## Background

The kanban is a cross-session task pool: `.osp/kanban.md` holds task rows across sessions, while `.osp/plan.md` keeps its session-checklist role and state.md's Current task mirrors the doing row. Updates go through `/osp-board` and `/osp-workflow` wiring — no hook changes. A move to done is hard-gated: the row's Spec must have every `- [ ]` criterion checked, otherwise the move is REFUSED with the missing items listed.

## Acceptance criteria

- [x] K1 `scripts/osp_board.py`: stdlib-only, import-clean; subcommands `add "task" [--spec path]` / `move <id> <status>` / `list`; single-file table format `| id | task | status | spec | updated | note |`; ids auto-increment (max existing +1); crashes degrade to exit 0, gate refusals exit 1 with a `REFUSED:` reason line
- [x] K2 parse/render round-trip: `parse_kanban(text)` + `render(rows)` reproduce canonical content; `|` in cells escaped
- [x] K3 `add`: appends a timestamped backlog row; empty task text refused
- [x] K4 `move`: to done with a spec having unchecked `- [ ]` → REFUSED, no mutation, missing items listed; to done with all-checked or absent spec → moves; backlog/doing/blocked move freely; unknown id refused
- [x] K5 `list`: prints the table plus per-status counts; missing/empty file → honest empty note, exit 0
- [x] K6 `/osp-board` command exists (canonical + .trae synced): drives add/move/list; states the never-hand-edit rule and refusal handling (finish criteria, never hand-edit)
- [x] K7 `/osp-workflow` wired (both copies): step 3 ensures a doing row for the task (add if missing) and the state.md Current task mirrors it; step 5 moves the row to done via /osp-board
- [x] K8 Durability: `.osp/kanban.md` is NOT gitignored — a committed cross-session record (contract.md precedent, not plan.md); reasoning frozen in the ADR
- [x] K9 ADR 2026-10-23-kanban-board.md: pool-vs-plan.md positioning, gate-in-mutation vs Stop-hook-gate (with the hand-edit bypass accepted at L0 and the hook extension named as the Phase 5 upgrade), durability decision — Alternatives considered mandatory
- [x] K10 TDD held (red before green per slice); `evals/test_osp_board.py` green (12 tests; seams: parse/render, add, move-gate, list, CLI e2e); existing suites unaffected (graph 24, eval 14, policy 13)
- [x] K11 Docs: docs/README kanban section; root README usage line + roadmap Phase 4 mark; digest refreshed; committed in English; this Spec → satisfied

## Write-back check

- [x] ADR needed? Yes — two traded decisions (K9)
- [x] Conventions changed? No — follows established script conventions (receipt honesty, exit-0 degradation, escaping)
- [x] Structure changed? Yes (new script/test/command) → digest refreshed before commit
