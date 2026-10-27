# ADR: Role cards as canonical package content (`roles/`)

- Date: 2026-10-22
- Status: superseded by 2026-10-27-role-system-database-and-server

## Context

The corrected multi-agent blueprint (docs/intent/multi-agent-workflow.md, correction 6) settled that role profiles are small, low-frequency markdown **files**, not database rows — 落点 then stated as `.osp/roles/*.md`. Two later facts supersede that path detail: (1) the repo adopted a BMAD-style dual-layer architecture — canonical package source at the root (committed), `.trae/` as the deployed instance; (2) `.osp/` is per-project runtime state (state/ledger/plan gitignored as rebuildable). The implemented Phase 2 workflow deferred roles wholesale to Phase 5; the user flagged on 2026-10-22 that role documents were never reflected. User decision the same day: canonical root `roles/`, cards + workflow wiring only.

## Decision

Role cards ship as canonical package content in `roles/` at the repo root (analyst / architect / engineer / reviewer), referenced by path from `/osp-workflow` at stage entry. No `.trae/roles/` copy: no host auto-loads arbitrary directories, and agents read the cards by path.

## Alternatives considered

- Blueprint path `.osp/roles/` — why not chosen: per-project runtime directory; cards are plugin content, not project state, and could be neither committed nor npx-distributed from there; conflicts with the ".osp is rebuildable runtime" semantics.
- Two-layer: built-in `roles/` plus project-level `.osp/roles/` overrides — why not chosen: requires override-priority rules before any demonstrated need; violates SCOPE-style governance (no new mechanism for behavior composable from existing ones). Revisit in Phase 5 if custom roles become a real requirement.

## Consequences

- Positive: role cards are committed, reviewable, and distribute through every future channel (npx installer, skills CLI, plugin marketplaces); Phase 5 becomes an upgrade — a task card assigns a role card to a sub-agent, no workflow rewrite.
- Negative / costs: the blueprint's stated path is superseded (recorded here); role cards add four files to maintain.
- Follow-ups: wire `/osp-workflow` stages to the cards now; Phase 5 may add a project-level override layer if a need is demonstrated.
