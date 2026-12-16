---
id: adr-2026-12-11-skill-surface-phase-consolidation
type: adr
work_item: K103
status: accepted
supersedes: null
owner: client
created: 2026-12-11
---

# ADR: Consolidate the skill surface by software-engineering phase (amends ADR 2026-12-07)

- Date: 2026-12-11
- Status: accepted (client decision)
- Amended: decision 2 is superseded by [ADR 2026-12-16 inline skill procedures](2026-12-16-inline-skill-procedures.md); every other decision stands.
- Amends: [ADR 2026-12-07 skill surface and external tool boundary](2026-12-07-skill-surface-and-external-tool-boundary.md) — decision 1 ("keep every skill") is replaced; every other decision stands. The [2026-12-11 osp-workflow demotion](2026-12-11-demote-osp-workflow-to-contract-directory.md) stands, and its contract directory is reused.

## Context

- The registered surface is 59 skills (60 directories; `osp-workflow` is already a contract directory). Their frontmatter descriptions total 18,711 characters, about 4.7k tokens loaded in every session.
- The 2026-12-07 decision kept every skill and removed duplicated wording. K86 executed that dedup, so each rule now has one owner; the remaining bloat is structural, not textual.
- 30 of the 59 are support entries: 26 stage helpers that rarely carry a user trigger and 4 internal contracts. The seven work-type commands (`feature`, `bug`, `refactor`, `experiment`, `architecture`, `algorithm`, `mvp`) are the product API; `osp-why` stays as the teaching entry and `serena` stays as the optional code-intelligence skill.
- Evidence: `skills/*/SKILL.md` frontmatter measurement; [K84 scan](../../.osp/context/scans/K84-architecture-scan.md); [2026-12-07 trim plan](../plans/2026-12-07-skill-surface-trim.md); [2026-12-11 demotion ADR](2026-12-11-demote-osp-workflow-to-contract-directory.md).

## Decision

1. **Consolidate to 29 registered skills by phase, merging each support skill into an existing owner.** No new skill name is invented and no retained skill is renamed; the seven work-type names and triggers are unchanged. The mapping lives in [Refactor Spec K103](../specs/2026-12-11-skill-surface-phase-consolidation.md).
2. **Thin entry, deep references.** Each owner keeps a `SKILL.md` of at most 120 lines with its mode table, gates, and stop rules; the absorbed body moves unchanged into `references/<mode>.md` and loads only for that mode.
3. **Demote four internal mechanics** (`osp-attention`, `osp-watchdog`, `osp-worklog`, `osp-extension`) into the shared-contract directory `skills/osp-workflow/`; they stop being registered skills.
4. **Keep `serena` as the optional code-intelligence skill.** It remains registered and its existing references stay valid; the fallback is still file reads + grep.
5. **Tag every registered description with its phase** (`Requirements & product`, `Process & team`, `Design & refactoring`, `Testing & quality`) and keep every old trigger word in that description.

## Plain-language summary (mandatory, ≤ 150 words)

Today OSP registers 59 skills, so every session carries about 18,700 characters of skill descriptions and the agent must choose among many near-neighbours. This decision keeps every command a user types — the seven work types and the 29 retained skill names — and merges the 26 stage helpers into the skill that already owns that phase. Four internal contracts (attention, watchdog, worklog, extension) move into the shared `osp-workflow` folder, and the Serena code-intelligence skill stays registered. Each owner becomes a short page with a mode table; the old text moves, unchanged, into references loaded only when needed. The cost is one large, mechanical migration of paths, roles, tests, and docs; the benefit is a surface less than half its current size with the same behavior.

## Alternatives considered

- Keep 59 and add a phase index only — rejected: it reduces documentation noise but not the per-session attention cost.
- Four mega-skills, one per phase — rejected: giant bodies, coarse triggers, worse routing.
- Merge the seven work types into one delivery skill — rejected: those names are the product API and the teaching surface.

## Consequences

- Positive: 59 → 29 registered skills; descriptions about 18.7k → 12.0k characters; one owner per phase; all public commands unchanged, including the `osp-why` teaching entry and `serena`.
- Negative / costs: 30 directories disappear; at least 719 `skills/osp-*` path references across 80 files and path-pinning tests must move in one refactor; a description that drops an old trigger regresses routing.
- Follow-ups: execute [Refactor Spec K103](../specs/2026-12-11-skill-surface-phase-consolidation.md); update SAD 05/09/12; rebuild the docs index; bump the package version and rebuild `plugin/`.
