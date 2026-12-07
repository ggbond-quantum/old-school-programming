# Skill surface trim — K84 execution plan

Sequencing only. The decision is
`docs/adr/2026-12-07-skill-surface-and-external-tool-boundary.md`; the evidence
is `.osp/context/scans/K84-architecture-scan.md`. Keep every skill. The work is
capability routing first, then wording dedup, then hygiene. No skill directory
is merged or deleted.

## Stage C — Mandatory capability routing (execute first)

- [x] C1 Capability check: at `osp-triage` step 6, before `.osp/plan.md` is
      written, read `.osp/capabilities.md`, match the task to installed items
      by name and description, mark each `required` or `optional`, and record
      `capability`, `tool`, and `fallback` in `.osp/plan.md`. Re-check at
      `osp-workflow` stage 6 and the role preflight. A missing required
      capability is `BLOCKED`; a missing optional capability records `none` and
      uses the OSP fallback.
      Files: `skills/osp-triage/SKILL.md:80-87`,
      `skills/osp-workflow/SKILL.md:59-66`, `roles/am/SKILL.md:33-42`.
      Verify: no plan starts without the three fields; required vs optional is
      explicit.
- [x] C2 Capability inventory: rewrite `osp_capabilities.py` as a per-agent
      inventory with no semantic classification:
      (a) remove `DOMAINS`, the pattern matcher, the overlap list, and the
      missing-domain logic; (b) scan each detected agent's skills, plugins, and
      MCP configs and list them by agent and kind with name and description;
      (c) render a compact file with agent counts, per-agent MCPs, and up to 20
      plugins per agent with descriptions; (d) render a full file with every
      skill, plugin, and MCP. The agent matches a task by name and description;
      the preference order (MCP, then non-overlapping plugin/skill, then the
      OSP fallback) lives in the triage and workflow prose.
      Files: `scripts/osp_capabilities.py`.
      Verify: no domain section appears; a compact file caps plugins at 20; the
      full file lists every item.
- [x] C3 Serena: no special entry. Serena appears in the inventory when
      installed; a missing Serena is not a blocker, and the OSP fallback is file
      reads and grep.
      Files: `skills/osp-triage/SKILL.md`, `skills/osp-workflow/SKILL.md`,
      `README.md`.
      Verify: the routing prose names the fallback; no optional row is needed.
- [x] C4 Role menu clarification: state that `[[menu]]` is a
      work-responsibility extension, not a tool whitelist; any role may use any
      capability from the inventory. Add the rule to the Preflight block of all
      12 role `SKILL.md` files, not only the AM Conventions block.
      Files: `roles/*/SKILL.md` (preflight section), `docs/CONTEXT.md`,
      `README.md:93-109`.
      Verify: every role preflight contains the sentence; no menu text implies
      a whitelist.
- [x] C5 Tests: cover auto-detection, per-agent skills/plugins/MCPs, the
      compact plugin cap, the full inventory, the absence of domain keys, and
      the capability-check fields; the Trae fixture and init integration still
      pass.
      Files: `tests/test_osp_capabilities.py` (new),
      `tests/test_osp_agent_scan.py`, `tests/test_osp_routing.py`.
      Verify: the test fails when the capability check is skipped.
- [x] C6 README: add an "External tools" section after Daily workflow
      (`README.md:77-95`) that documents the inventory check, the three
      eligible source types, and the role-menu rule.

## Stage A — Wording dedup; every skill stays functionally independent

For each cluster: choose one owner, remove duplicated text from the other
skills, and replace it with a reference to the owner. No skill is merged.

- [ ] A1 Routing table: `osp-triage` owns it; `osp-workflow` references it.
      Files: `skills/osp-workflow/SKILL.md:16-24`,
      `skills/osp-triage/SKILL.md:97-105`.
- [ ] A2 Execution cluster: `osp-tdd` owns the loop, seams, anti-patterns;
      `osp-build` owns readiness, one-shot/full split, the three essentials,
      commit gate, stop-at-built, parent-branch mode, and refactor mode;
      `osp-implement-spec` owns the ticket graph and L0/L1 dispatch and
      references build for those modes. Remove duplicated loop, parent-branch,
      and refactor rules.
      Files: `skills/osp-tdd/SKILL.md:27-69`,
      `skills/osp-build/SKILL.md:144-167`,
      `skills/osp-implement-spec/SKILL.md:59-120`.
- [ ] A3 Document cluster: `osp-propagate` owns the SAD/TRD/CONTEXT/index
      writeback steps; `osp-doc` owns living-doc rules and the template index;
      `osp-doc-review` owns the checks. Remove repeated update sets.
      Files: `skills/osp-propagate/SKILL.md:29-47`,
      `skills/osp-doc/SKILL.md:32-49`,
      `skills/osp-doc-review/SKILL.md:40-62`.
- [ ] A4 State cluster: `osp_board.py` + `osp-board` own board columns;
      `osp-attention` owns the ticket schema; `osp-status` only reads.
      Files: `scripts/osp_board.py:40`, `skills/osp-board/SKILL.md:14`,
      `skills/osp-attention/SKILL.md:20-43`, `skills/osp-status/SKILL.md:8-17`.
- [ ] A5 Framing cluster: `osp-grill` owns the Socratic categories and round
      caps; `osp-problem-definition` owns the stage, tier, and gate and
      references grill; `osp-advanced-elicitation` owns the critique method
      bank and removes the Socratic category copy; `osp-brainstorming` owns
      divergent techniques and removes the framing copy.
      Files: `skills/osp-grill/SKILL.md:13-30`,
      `skills/osp-problem-definition/SKILL.md:53-111`,
      `skills/osp-advanced-elicitation/SKILL.md:26-36`,
      `skills/osp-brainstorming/SKILL.md:33-106`.
- [ ] A6 PRD cluster: `osp-prd` owns the six-file scaffold; `osp-product-brief`
      owns guided/autonomous discovery and the brief; `osp-prfaq` owns the
      Working Backwards stages; `osp-ux` owns flows/states/accessibility.
      Remove repeated discovery steps and cross-reference.
      Files: `skills/osp-prd/SKILL.md:31-42`,
      `skills/osp-product-brief/SKILL.md:20-55`,
      `skills/osp-prfaq/SKILL.md:20-62`, `skills/osp-ux/SKILL.md:33-45`.
- [ ] A7 Architecture cluster: `osp-architecture-design` owns the spine, NFR
      sweep, and sole SAD writer rule; `osp-domain-modeling` owns the glossary
      and bounded contexts; `osp-codebase-design` owns the module/seam map;
      `osp-prototype` owns the prototype branch and capture. Remove the
      repeated "sole writer" rule from the three; they reference the owner.
      Files: `skills/osp-architecture-design/SKILL.md:19-40`,
      `skills/osp-domain-modeling/SKILL.md:22-62`,
      `skills/osp-codebase-design/SKILL.md:72-95`,
      `skills/osp-prototype/SKILL.md:30-45`.
- [ ] A8 Setup cluster: `osp-bootstrap` owns setup verification and the
      contract; `osp-project-context` owns the managed agent-instruction block,
      policy, and ledger; remove the duplicate repository scan.
      Files: `skills/osp-bootstrap/SKILL.md:10-20`,
      `skills/osp-project-context/SKILL.md:29-40`.
- [ ] A9 Review/merge cluster: `osp-code-review` owns review layers and timing;
      `osp-receive-review` owns the response protocol; `osp-merge` owns the
      merge gate; `osp-pr` owns the stage PR and the AM first-pass checklist;
      merge references the first pass instead of repeating it.
      Files: `skills/osp-code-review/SKILL.md:21-121`,
      `skills/osp-receive-review/SKILL.md:14-76`,
      `skills/osp-merge/SKILL.md:45-84`, `skills/osp-pr/SKILL.md:69-76`.
- [ ] A10 Explanation cluster: `osp-workflow/teaching.md` owns style and
      re-pitch; `osp-why` explains state and blocks; `osp-help` stays static and
      lists only the seven workflows. Remove duplicated style rules.
      Files: `skills/osp-workflow/teaching.md:17-46`,
      `skills/osp-why/SKILL.md:24-29`, `skills/osp-help/SKILL.md:57-65`.
- [ ] A11 Evidence cluster: `osp-architecture-scan` owns the `file:line` map and
      receipt; `osp-architecture-design` and `osp-integrated-acceptance`
      reference it. Remove repeated evidence-format text.
      Files: `skills/osp-architecture-scan/SKILL.md:38-155`,
      `skills/osp-architecture-design/SKILL.md:19-40`,
      `skills/osp-integrated-acceptance/SKILL.md:59-80`.
- [ ] A12 MVP bootstrap: `osp-mvp` owns the greenfield route and entry checks;
      `osp-architecture-design` owns the bootstrap SAD creation and the sole
      SAD/change-TRD writer rule. Remove the competing bootstrap text; each
      references the other.
      Files: `skills/osp-mvp/SKILL.md:25-62`,
      `skills/osp-architecture-design/SKILL.md:19-40`.
- [ ] A13 Sole-writer rule: `osp-architecture-design` owns it; `osp-propagate`
      and the feature/bug/mvp architecture route files reference it instead of
      restating it.
      Files: `skills/osp-architecture-design/SKILL.md:251`,
      `skills/osp-propagate/SKILL.md:11`,
      `skills/osp-feature/routes/feature-architecture.md:55`,
      `skills/osp-bug/routes/bug-architecture.md:80`,
      `skills/osp-mvp/routes/mvp-greenfield.md:51`.

## Stage D — Machinery and hygiene (behavior-preserving)

- [ ] D1 Health cluster: `osp-watchdog` owns the check list; `osp_check`,
      `osp_metrics`, and `osp_docs_index` keep their commands but share one
      implementation of each check.
      Files: `scripts/osp_watchdog.py`, `scripts/osp_check.py`,
      `scripts/osp_metrics.py`, `scripts/osp_docs_index.py`.
      Verify: same normal/degraded/frozen output; tests green.
- [ ] D2 Delete the orphan `templates/trd-change.md`.
- [ ] D3 README: correct the inventory to 58 skills and 22 scripts; add the
      dedup ownership map, the role-menu extension rule, and migration notes.
      Files: `README.md:11`, `README.md:160-180`.
- [ ] D4 Fix the duplicate `K83` board row.
      Files: `.osp/kanban.md:81`, `.osp/kanban.md:92`.
- [ ] D5 Remove stale `.pyc` and `.pytest_cache` from disk (untracked; no
      commit).
- [ ] D6 Mark the accepted graph/eval ADRs as superseded and archive the dead
      references.
      Files: `docs/adr/2026-10-23-module-eval-metrics.md`,
      `docs/adr/2026-10-23-import-graph-l05.md`.
- [ ] D7 Add routing tests: every skill keeps a distinct owner for each
      duplicated rule; every role menu target exists; the capability check is
      mandatory.
      Files: `tests/test_osp_routing.py`, `tests/test_osp_teaching_layer.py`.
- [ ] D8 Regenerate `plugin/` only after the text changes; it is generated and
      gitignored.

## Stage E — Writeback after the decision (K84 stage 9)

- [ ] E1 SAD 03: add the capability routing boundary and the role-menu
      extension rule to the systems/role tables.
      Files: `docs/sad/03_context_and_scope.md:33-51`.
- [ ] E2 SAD 05: mark the skill ownership map; no skill is removed.
      Files: `docs/sad/05_building_block_view.md:139-159`.
- [ ] E2b SAD 05 role section: change "which skills a role may use" to the
      menu-extension rule; a role menu is not a whitelist.
      Files: `docs/sad/05_building_block_view.md:105-110`.
- [ ] E3 SAD 09: add the decision log row and the full ADR index row; the row
      says it amends the 2026-10-30 native-capability-routing decision.
      Files: `docs/sad/09_architecture_decisions.md:26-30`,
      `docs/sad/09_architecture_decisions.md:75-80`.
- [ ] E4 SAD 12: add the capability routing and role-menu terms.
      Files: `docs/sad/12_glossary.md:15-64`.
- [ ] E5 Rebuild and check the docs index; run the SAD check.
      Commands: `python scripts/osp_docs_index.py rebuild`,
      `python scripts/osp_docs_index.py check`, `python scripts/osp_sad_check.py`.

## Verification for every item

```bash
python -m pytest
python scripts/osp_docs_index.py rebuild
python scripts/osp_docs_index.py check
python scripts/osp_sad_check.py
```

Also grep `skills/`, `roles/`, `.osp/`, `README.md`, `docs/README.md`, current
`docs/trd/`, `tests/`, `hooks/`, the current SAD/ADR set, and `docs/CONTEXT.md`
for duplicated rule text and stale references. Exclude only historical
archives: `docs/specs/`, `docs/plans/`, `docs/trd/archive/`, and
`docs/prd/archive/`.

## Proposed child work items (created only after the ADR is accepted)

| Child | Stage | Type | Note |
|---|---|---|---|
| K85 | C | feature | Mandatory capability routing; execute first |
| K86 | A | refactor | Wording dedup; every skill stays independent |
| K87 | D | refactor | Machinery and hygiene |
