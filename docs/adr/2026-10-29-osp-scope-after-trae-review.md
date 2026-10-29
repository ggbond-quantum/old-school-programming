# ADR: OSP scope after the Trae capability review

- Date: 2026-10-29
- Status: accepted

## Context

The first necessity report (`docs/research/2026-10-29-osp-necessity-vs-trae.md`) graded OSP against the general beginner market and recommended merging the document pipeline, orchestration, roles, and architecture analysis into Trae. The author rejected three of those calls: Trae fixes Plan/Spec output under `.trae/` (gitignored here) while `docs/` is the team-visible location; forced per-role subagent dispatch is deliberate context protection; and the role server carries per-role worklogs plus module visualization/evaluation that Trae does not provide.

## Decision

Keep the author/team differentiators, and merge only the transport:

1. **Keep** the `docs/` document pipeline (PRD/TRD/Spec/Plan/ADR + size tiers + write-back), the forced per-role dispatch controller, per-role worklogs, the commit gate, the Spec-bound kanban gate, the optional module graph/evaluation, and the thin multi-host package.
2. **Merge** boundary enforcement into Trae Hooks, role execution into Trae Subagents, checklist mechanics into Trae Plan/Spec, bootstrap into `osp-build`, installer/CLI into the plugin market, and generic skills into the marketplace.
3. **Drop** the console shells beyond the module view and the full self-built installer runtime.
4. Position the verdict by audience: **necessary for the author/team**, **conditionally necessary for the general beginner market**.

## Alternatives considered

- Full merge into Trae — why not: loses team-visible `docs/`, role accountability, and architecture views.
- Keep every current subsystem — why not: the server shell, full console, and installer duplicate native capabilities and carry maintenance cost.
- Drop OSP entirely — why not: the teaching protocol and hard gates remain unique.

## Consequences

- The maintained surface shrinks to the four differentiators plus their data.
- `docs/` stays the canonical team document location; `.trae/` stays a local deployment.
- The server can shrink to a file ledger plus optional static module views; the commit gate and worklogs remain.
- The report and Spec/Plan carry the two-audience verdict; future features must first ask whether Trae already ships the capability.
