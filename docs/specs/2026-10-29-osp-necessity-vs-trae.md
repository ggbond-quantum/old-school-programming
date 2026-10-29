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

## Revision 1 — author feedback (2026-10-29)

The author rejected three Merge/Drop calls. This revision changes the matrix and the verdict; the report is `docs/research/2026-10-29-osp-necessity-vs-trae.md` (gitignored).

- [x] R1 Document pipeline is Keep (the `docs/` location and PRD/TRD/ADR governance) with only the checklist mechanics merged; the fixed `.trae/` location and `.gitignore:33` are cited.
- [x] R2 Orchestration is Keep (the forced per-role dispatch controller) + Merge (Trae Subagent transport); the independent-context rationale is cited.
- [x] R3 Role worklogs, module visualization, and module evaluation are Keep (optional); only the server shell is Merge.
- [x] R4 The verdict is two-audience: necessary for the author/team; conditionally necessary for the general beginner market.
- [x] R5 The matrix counts match the revised labels: Keep 7 / Merge 4 / Keep-optional 2 / Drop 1, with rows 3, 4, 5 marked as Keep+Merge hybrids.
- [x] R6 The scope decision is recorded in `docs/adr/2026-10-29-osp-scope-after-trae-review.md`.

## Out of scope

- Implementing any recommendation from the report.
- Comparing Claude Code / Codex / BMAD beyond a short portability note.
- Pricing, enterprise, or marketplace publishing analysis.
