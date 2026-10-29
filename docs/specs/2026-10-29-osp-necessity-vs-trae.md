# Spec: OSP necessity vs Trae native capabilities

- Date: 2026-10-29
- Status: satisfied
- traces_to: none — T-medium
- Tech refs: none (research task)

## Background

Trae now ships Plan/Spec/Goal workflows, Skills, Rules, Memories, Hooks (including Stop blocking), custom Agents, Subagents, agent review, codebase indexing, MCP, CLI, and a plugin marketplace. OSP re-implements parts of this stack (documents, evidence gate, roles, orchestration, board) and adds beginner-oriented constraints. This evaluation decides, per capability, whether OSP should keep it, merge it into a Trae-native feature, or drop it.

## Acceptance criteria

- [x] C1 The report exists at `docs/research/2026-10-29-osp-necessity-vs-trae.md` with: executive summary, method, Trae capability inventory, OSP capability inventory, comparison matrix, per-capability Keep/Merge/Drop, overall necessity verdict, counter-evidence, recommendations, and a Sources list.
- [x] C2 Every Trae capability claim cites an official docs URL; every OSP claim cites a repo path (file or line range).
- [x] C3 The comparison matrix covers all 13 OSP capability groups defined in the Plan.
- [x] C4 The verdict is one of necessary / conditionally necessary / unnecessary, supported by at least three reasons and an explicit counter-argument section.
- [x] C5 The reviewer re-fetched at least 3 cited URLs and verified every cited repo path exists; broken or stale citations are fixed before close-out.

## Write-back check

- [x] New decision? → no ADR unless the user adopts the recommendation
- [x] Architecture/conventions changed? → no
- [x] Structure changed? → no `osp_init`
- [x] Close-out? → commit the Plan and Spec through the gate; move K11 to `done`; check `.osp/plan.md`

## Out of scope

- Implementing any recommendation from the report.
- Comparing Claude Code / Codex / BMAD beyond a short portability note.
- Pricing, enterprise, or marketplace publishing analysis.
