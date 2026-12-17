---
type: sad
version: 0.7.0
applies_to: 0.7.0
---

# 09 Architecture Decisions

> Up: [index.md](index.md) · Previous: [08 Crosscutting concepts](08_crosscutting_concepts.md) · Next: [10 Quality requirements](10_quality_requirements.md)

## The conflict rule

**The latest architecture decision wins.**

1. The decision log below is ordered by date, newest first. The first entry that
   addresses a topic is the current decision for that topic.
2. If an ADR declares `supersedes`, follow the chain to its tail; the tail is
   current.
3. The SAD is a synthesis. A SAD text edit alone is **not** a decision. If the
   SAD and an accepted ADR disagree, the ADR wins and the SAD is corrected.
4. To change a decision: write and accept a new ADR (or a dated decision-log
   entry), then update the affected SAD views in the same work item.
5. A decision that is not recorded in an ADR or this log is not an architecture
   decision, even if it is implemented in code.

## Decision log

| Date | Decision | Record | Status | Supersedes |
|---|---|---|---|---|
| 2026-12-17 | The `ui-designer` role package is removed (client decision): the PM owns every UI design detail through `osp-problem-definition` (brainstorm, grill, repeat with the same tier caps and four-question rounds) and records confirmed details in the Feature Spec `## UI design`; the engineer implements UI and takes over game-engine operation, game-asset management, and 3D modeling; no new role, skill, route, stage, or document type is added; the worker order string and designer waiver stand; history is not rewritten. | [ADR 2026-12-17 remove ui-designer role](../adr/2026-12-17-remove-ui-designer-role.md) | accepted | Supersedes the `ui-designer` role and wake rule of the K106 role surface and 2026-12-10 super-agent worker layer; the worker order and PM/engineer boundaries stand. |
| 2026-12-17 | Slice terminology rename (client decision): the item's main Spec is the **item Spec** and each vertical slice's Spec is a **slice Spec**; slice skeletons carry front-matter `slice_of: K<n>` (formerly `parent:`) and optional `item_branch` (formerly `parent_branch`); the item Spec keeps a `## Slice index` (formerly `## Child index`); parent-branch mode is **item-branch mode**; MVP foundation child/children become foundation slice/slices. Terminology only — every dispatch, verification, and merge mechanism of the 2026-12-16 ADRs stands; real parent/child work items (Experiment children, Bug diagnostic children, kanban `parent` column, `osp_board.py`) keep their names; pre-2026-12-17 records are not rewritten. | [ADR 2026-12-17 slice terminology](../adr/2026-12-17-slice-terminology.md) | accepted | Amends the terminology of the 2026-12-16 unified slice dispatch and osp-tickets decisions (including the child Spec skeleton keys and Child index of the osp-tickets follow-up); all mechanisms stand. |
| 2026-12-17 | `osp-dispatch` is registered as a shared AM/PM `Process & team` skill (client decision): a two-part body (placement self-check + dispatch execution) with the read-only `scripts/osp_dispatch_check.py` checker; `skills/osp-workflow/dispatch.md` is dissolved — Orca adapter, stage handoff, handoff budget, lead roles, worker order, and triggers move to `protocol.md`, presentation to `osp-attention` step 5, dispatch mechanics to the skill; duty prose, size history, and child pointers are deleted against their verified owners; the registered surface is 38; no gate, budget, or hard-rule semantics change. | [ADR 2026-12-17 register osp-dispatch](../adr/2026-12-17-register-osp-dispatch-skill.md) | accepted | Supersedes the `dispatch.md` theme ownership of the 2026-12-16 theme reorganization; the one-owner-per-rule discipline stands. |
| 2026-12-17 | Prose-pinning tests are retired repo-wide (client decision): no test asserts an English prose sentence from a Markdown doc; structure, script-behavior, and negative-guard cores stay (405 keep / 61 rewrite / 7 delete per the exhaustive audit); dispatch-related tests follow the migration; behavior coverage moves to scripts such as `osp_dispatch_check.py`. | [ADR 2026-12-17 retire prose-pinning tests](../adr/2026-12-17-retire-prose-pinning-tests.md) | accepted | Supersedes the "re-point without weakening" test posture of the 2026-12-16 theme reorganization for prose assertions only. |
| 2026-12-16 | The bootstrap contract mechanism is retired (K141, client decision): the `skills/osp-init` bootstrap recipe, `scripts/osp_bootstrap.py`, the `BSP-*` eval suite, the docs/SAD bootstrap entries, the `.osp/bootstrap/` ignore lines, and their test pins are deleted; `/osp-init` keeps only its normal init flow and the `customize`/`project-context` recipes. | [ADR 2026-12-16 retire bootstrap contract](../adr/2026-12-16-retire-bootstrap-contract.md) | accepted | Supersedes the Phase 3 bootstrap contract mechanism (K128/K129 deployment guidance); historical records stand. |
| 2026-12-16 | Serena's full toolset opens for OSP use (client decision): symbol mutations (`rename_symbol`, `replace_symbol_body`, `insert_*`, `safe_delete_symbol`), file writes, `execute_shell_command`, JetBrains mutations/debug, and the REPL facades are usable under the normal role and edit discipline; only memory writes and `onboarding` stay closed (memory reads remain available); the fallback stays file reads + grep and the reviewer role stays read-only. | [ADR 2026-12-16 Serena open tool access](../adr/2026-12-16-serena-open-tool-access.md) | accepted | Supersedes the read-only tool restriction of the K96 Serena code-intelligence Spec; the optional/non-gate posture and fallback stand. |
| 2026-12-16 | Skill procedures move back into their `SKILL.md` (client decision): each registered OSP skill carries the necessary flow inline (Trigger / Procedure / optional Recipes / Gates / Stop, at most 120 lines, 60 for atom skills); `## Modes` is renamed `## Recipes` and lists only genuine method/route documents; the owner-body files `references/osp-<owner>.md` are deleted; reference filenames drop the `osp-` prefix across skill directories and `skills/osp-workflow/`; `serena` and historical records stay untouched. | [ADR 2026-12-16 inline skill procedures](../adr/2026-12-16-inline-skill-procedures.md) | accepted | Supersedes decision 2 of the 2026-12-11 skill surface phase consolidation ADR; decisions 1, 3, 4, and 5 stand. |
| 2026-12-16 | Follow-up to the osp-tickets decomposition skill (client decision): a child Spec skeleton is a draft-state Spec file, not a new artifact type — it lives flat in `docs/specs/` under the canonical `<yyyy-mm-dd>-<slug>.md` name (the slug describes the slice behavior; parentage lives in front-matter, never in the filename), carries `work_item: K<parent>` plus `parent: K<parent>` and the skeleton keys `size`, `covers`, `verify`, `blocked_by`, `parent_branch` as optional commented keys in `templates/spec/spec.md`, and the parent Spec keeps a `## Child index` link table; before each slice's implement dispatch the PM completes the skeleton into an executable Spec through `osp-spec`, and it freezes at acceptance. | This log entry; completes decision 1 of [ADR 2026-12-16 osp-tickets decomposition skill](../adr/2026-12-16-osp-tickets-decomposition-skill.md) | accepted | — |
| 2026-12-16 | Orca is the only execution transport (K126, client decision): when Orca is unavailable the agent reports the blocker to the user and stops — no sequential single-host fallback; the L0/L1 execution-mode vocabulary is deleted from the active surface (docs overview, SAD views, AM role, build/PR references, worklog contract), and `osp_events.recover` drops `orca_unavailable`, the `mode` field, the L0 fallback record, and `--orca-unavailable`; the analysis-depth L0/L0.5/L1 labels in bootstrap/init are a different vocabulary and stay. | [ADR 2026-12-16 Orca-only transport](../adr/2026-12-16-orca-only-transport.md) | accepted | Supersedes the no-Orca fallback clause of the 2026-12-12 Orca-only adapter ADR; the mode removal stands. |
| 2026-12-16 | Follow-up to the theme reorganization (client decision): the dispatch execution mechanics (brief builder, Orca command shapes, worker-start/done writeback, monitoring, parallel limits, recovery) move from `skills/osp-triage/references/osp-dispatch.md` into `skills/osp-workflow/dispatch.md` as "Dispatch execution (Orca commands)"; the file is deleted, the osp-triage dispatch mode and osp-tickets pointers re-point to the shared contract, and pinned tests re-point without weakening; behavior-preserving. | [ADR 2026-12-16 osp-workflow theme reorganization](../adr/2026-12-16-osp-workflow-theme-reorganization.md) | accepted | Completes the 2026-12-16 theme reorganization: dispatch execution joins the dispatch theme owner. |
| 2026-12-16 | `skills/osp-workflow/` is reorganized into one contract theme per file (client decision): `dispatch.md` (handoff, budget, placement, worker order, presentation assignment, triggers/channels, plus the merged Orca adapter rules), `delivery-git.md` (commit gate, flow, messages, branch model, merge queue), and `review.md` (timing, three matrices, severity, reviewer artifacts) are added; `protocol.md` narrows to the stage pipeline, gates, and pointers (filename kept); `orca-adapter.md` is deleted; T-large lane gates move to the two refactor routes, Experiment checks/freeze to `osp-experiment`, P0 containment and Bug/Experiment child handoffs to `osp-bug`/`osp-experiment`, and router/worker-lead duty prose plus the worklog two-commit checklist to `roles/am`/`roles/pm`; behavior-preserving — no gate, budget, or hard-rule semantics change. | [ADR 2026-12-16 osp-workflow theme reorganization](../adr/2026-12-16-osp-workflow-theme-reorganization.md) | accepted | Amends the 2026-12-11 one-owner-per-rule decision (protocol.md no longer owns review matrices, commit flow, branch model, lead roles, triggers, placement, handoff/budget, P0 containment, or lane gates); folds the 2026-12-12 Orca-only adapter file into `dispatch.md`. |
| 2026-12-16 | `osp-tickets` is added as the PM decomposition-decision skill (client decision): it owns when to slice, slice validity, the wide-refactor exception, coverage, skeleton fields, and ordering; feature-agile T-medium gains a decomposition stage before implement, T-large Feature/Bug behavior lands as one or more behavior/fix tickets (single-root-cause Bug stays one batch), MVP stage 12 invokes it with caps unchanged; ticket-graph execution, TDD/sizing, and dispatch mechanics stay with their owners; each slice's engineer handoff opens its own fresh window in the item worktree, never a per-slice K/branch/worktree. | [ADR 2026-12-16 osp-tickets decomposition skill](../adr/2026-12-16-osp-tickets-decomposition-skill.md) | accepted | Narrowly amends decision 2 of the 2026-12-07 skill surface ADR ("No new skill is added" governed the capability-routing trim). |
| 2026-12-15 | The declarative extension interface is retired (K124): the contract, validator, templates, empty registry, protocol step, session-checklist field, and tests are deleted; a future discipline uses a Feature/Refactor/Architecture item or an external skill, not a registry. | [ADR 2026-12-15 retire extension interface](../adr/2026-12-15-retire-extension-interface.md) | accepted | Supersedes the 2026-12-10 extension interface ADR. |
| 2026-12-13 | The role package is two files, `SOUL.md` + `SKILL.md` (K120): `role.toml` is retired, the persona and the role's `## Skills` table live in SOUL.md, the brief builder and installer load/seed two files, and role-to-skill ownership follows the routes (AM routes; PM owns the delivery workflows; the reviewer owns review; the architect owns design documents and propagation). | [ADR 2026-12-13 role package](../adr/2026-12-13-role-package-two-files.md) | accepted | Supersedes decisions 1–3 of the 2026-12-05 role package ADR (`role.toml` retired). |
| 2026-12-12 | The document skills are rebuilt by type (K109): `osp-doc` is deleted and `osp-prd`, `osp-trd`, `osp-sad`, `osp-adr`, `osp-spec` each own one document type; `osp-doc-review` and `osp-propagate` become independent; `skills/osp-workflow/doc-system.md` owns the container rules; the PRD is phased, the TRD appears only on a technical-route change, the Spec replaces Plan, and the product brief/PRFAQ/UX skills are deleted. | [ADR 2026-12-12 document-system type skills](../adr/2026-12-12-document-system-type-skills.md) | accepted | Reverses the K103 merge for the document skills; retires the Plan document type. |
| 2026-12-12 | `relay` and `direct` interaction modes are removed (K108): the `client_interaction` field and both mode labels are gone, the AM is always the router and the PM never duplicates it, and `skills/osp-workflow/orca-adapter.md` is the only multi-agent adapter; when Orca is unavailable the host runs the same chain without a mode label. | [ADR 2026-12-12 Orca-only adapter](../adr/2026-12-12-orca-only-adapter.md) | accepted; the no-Orca fallback clause is superseded by [2026-12-16 Orca-only transport](../adr/2026-12-16-orca-only-transport.md) | Reverses the mode parts of the 2026-12-08 direct Q&A and 2026-12-09 PM front relay decisions. |
| 2026-12-12 | `osp-attention` and `osp-watchdog` are re-registered as `Process & team` skills (K107), reversing the K103 internal-contract decision for those two only: their complete bodies move to `references/`, the `skills/osp-workflow/` copies are removed, `worklog` and `extension` remain internal contracts, and the registered surface is 31. | [ADR 2026-12-12 re-register attention and watchdog](../adr/2026-12-12-reregister-attention-and-watchdog.md) | accepted | Reverses decision 3 of the 2026-12-11 skill-surface ADR for attention and watchdog only. |
| 2026-12-11 | The role surface shrinks to eight roles (K106): `b-analyst`, `ux-designer`, and the retired `dev` package are removed; the PM absorbs the analyst framing and UX contract through `osp-problem-definition`, `osp-prd`, and `osp-init`, while `ui-designer` keeps visual UI, game-engine, asset, and 3D work; `builder`, the delivery chain, and the decision leads remain. | [Refactor Spec K106](../specs/2026-12-11-role-surface-slimming.md) | accepted | — |
| 2026-12-11 | The skill surface consolidates by software-engineering phase (client decision): 59 registered skills → 29 by merging 26 support skills into existing phase owners (no new or renamed skill; the seven work-type commands unchanged), demoting `osp-attention`/`osp-watchdog`/`osp-worklog`/`osp-extension` into `skills/osp-workflow/`, and keeping the `serena` code-intelligence skill; each owner keeps a ≤120-line `SKILL.md` and moves the absorbed body to `references/`; descriptions carry a phase label and every old trigger. | [ADR 2026-12-11 skill surface phase consolidation](../adr/2026-12-11-skill-surface-phase-consolidation.md) | accepted | Amends decision 1 of the 2026-12-07 skill surface ADR; the 2026-12-11 osp-workflow demotion stands. |
| 2026-12-11 | One owner per rule: the owner skill holds the full text and `skills/osp-workflow/protocol.md` keeps one summary sentence plus the owner path for capability routing, review depth, worklog discipline, stage PR, merge-queue detail, Bug child handoffs, Experiment freeze, and the extension contract; `protocol.md` stays canonical for the shared stage pipeline, document tiers, review matrices, severity, commit flow, branch model, lead roles, client modes, triggers, placement, handoff and budget, done gate, P0 containment, and lane gates. | [ADR 2026-12-11 one owner per rule](../adr/2026-12-11-one-owner-per-rule-summaries.md) | accepted | Amends decision 2 of the 2026-12-11 osp-workflow demotion ADR. |
| 2026-12-11 | `skills/osp-workflow/` is demoted from a registered skill to the shared-contract document directory (client decision): `SKILL.md` is removed, `protocol.md`/`teaching.md`/`roundtable.md` keep their paths with a README ownership index, duplicated wording points to the owner skills (stage PR → `osp-pr`, merge gate → the `osp-pr` merge recipe, worklog schema → `osp-worklog`, extension contract → `osp-extension`, capability detail → `osp-triage`), tests read `protocol.md`, and no surface presents `/osp-workflow` as a user command. | [ADR 2026-12-11 demote osp-workflow](../adr/2026-12-11-demote-osp-workflow-to-contract-directory.md) | accepted | Amends the 2026-12-07 skill surface decision ("keep every skill") for this one directory. |
| 2026-12-10 | Super-Agent worker layer (K95): three lead roles — router (AM, delivery intake/branch/PM handoff/merge/close), worker lead (PM, delivery client interface, requirement, specialist chain, review loop, commit batch, done signal; relay router), and decision lead (architect/algo-designer, user-initiated architecture/algorithm routes); one delivery item = one branch = one worktree; direct handoffs are router→PM and PM→specialist only; the requirement artifact commits first and the PM commits architecture docs, implementation docs, code, then `.osp/` after review passes; architecture/algorithm routes are user-initiated and have no AM/PM above them. | [ADR 2026-12-10 Super-Agent worker layer](../adr/2026-12-10-super-agent-worker-layer.md) | accepted | Supersedes the delivery client-presentation part of the 2026-12-08 direct Q&A decision and the per-role session child-branch part of the 2026-12-08 AM dispatch decision. |
| 2026-12-10 | OSP reserves a declarative extension interface (K98): `.osp/extensions.json` schema 1 lists disciplines with stages, checks, document requirements, an optional skill, and advisory/required enforcement; activation is the opt-in `Extensions:` line in `.osp/plan.md`; `scripts/osp_extension.py` validates; no executable hooks and no new work type. | [ADR 2026-12-10 extension interface](../adr/2026-12-10-osp-extension-interface.md) | superseded by [2026-12-15 retire extension interface](../adr/2026-12-15-retire-extension-interface.md) | — |
| 2026-12-10 | Orca-native placement (K94): a work item maps to one Orca workspace (worktree) with branch `feat/K<n>-<slug>`; placement follows Orca's own project settings and OSP follows the `orca worktree create` receipt without second-guessing drives or roots; the OSP-side worktree-path contract (root record, same-drive rule, base-path pinning, C: default refusal, root-escape failure) is cut; every role that receives a stage runs the placement self-check, and a missing worktree or branch is created only with user consent; direct mode pre-creates the item workspace before handoff, relay relies on the self-check alone. | [ADR 2026-12-10 Orca-native placement](../adr/2026-12-10-orca-native-placement.md) | accepted | Supersedes the placement sections of the 2026-12-08 AM dispatch decision. |
| 2026-12-08 | The AM captures the client working directory before triage and pins the Orca project `worktree-base-path` inside it; every bot session gets one child branch created with `orca worktree create`, never `new-child`/`new-top-level`; a child branch is never reused and integrates into the work-item branch. | [ADR 2026-12-08 AM dispatch](../adr/2026-12-08-am-dispatch-branch-session.md) | accepted; the per-role session branch part is superseded by K95 for delivery work | Amends the 2026-12-08 worktree placement fix. |
| 2026-12-07 | Keep every OSP skill independent; dedup wording with one owner per rule; make capability routing mandatory over a per-agent inventory that considers MCP, non-overlapping plugins, and non-overlapping skills; a role menu is an extension, not a whitelist. Amends the 2026-10-30 native capability routing decision. | [ADR 2026-12-07 skill surface](../adr/2026-12-07-skill-surface-and-external-tool-boundary.md) | accepted | Amends 2026-10-30 native capability routing. |
| 2026-12-07 | The legacy `.osp/roles.db` is deleted (client decision, K81): no reader in the current version, cleanup FROZEN opt-in removed, the durable audit trail is the tracked worklogs and specs. | K81 board row; SAD 11 risk D2 resolved | accepted | — |
| 2026-12-07 | The repository is one OSP bundle installed by each host's native command; user/project scope follows host support; OSP_ROOT is injected; plugin-native hosts are not double-wired; legacy copies need explicit confirmation. | [ADR 2026-12-07 plugin installation](../adr/2026-12-07-plugin-installation.md) | accepted | Amends the 2026-10-29 plugin package and 2026-10-30 install surface decisions. |
| 2026-12-06 | Code naming is governed by `docs/sad/views/code-conventions.md`: five language-neutral principles + a per-language instantiation table (Python, JavaScript); cross-file data fields are always `snake_case`; advisory only, new languages join by ADR. | [ADR 2026-12-06 code naming](../adr/2026-12-06-code-naming-conventions.md) | accepted | Supersedes the naming section of the archived 2026-10-22-osp conventions. |
| 2026-12-06 | `osp-init` is a state bootstrapper with a read-only `.osp/` integrity checker; unsafe paths are refused; malformed state degrades without overwriting; the skill uses a fixed output skeleton, state-based handoff, and a Never boundary. | [ADR 2026-12-06 osp-init v2](../adr/2026-12-06-osp-init-spec-v2.md) | accepted | — |
| 2026-12-06 | MVP is the seventh user-facing workflow: a first product from an empty repository, a full PRD/SAD/TRD/ADR set, four client gates, and one foundation plus vertical-slice children. | [ADR 2026-12-06 MVP](../adr/2026-12-06-mvp-as-seventh-workflow.md) | accepted | Amends the six-type count in the 2026-12-05 refactor ADR. |
| 2026-12-06 | The worklog contract moves to a dedicated `osp-worklog` skill; schema v2 (minute-stamp `date`, `role_id`, `commit`, `spec`, `orca_session_id`, `worktree_id`, `decision`-marked records); consumers dual-read legacy generations; no migration and no mechanical gate. | [ADR 2026-12-06 worklog schema](../adr/2026-12-06-worklog-schema-and-skill.md) | accepted | Amends the 2026-12-05 worklog-first injection ADR (`session_ref` → `orca_session_id`). |
| 2026-12-05 | `osp-doc` is the document-management skill: living SAD + PRD carry revision history; templates are grouped one directory per document type; the TRD stays change-level, aligned to the external guide (15 chapter files, quick/standard/full tiers); legacy docs are archived with redirects; enforcement is advisory plus extended `osp_sad_check`. | [ADR 2026-12-05 document management](../adr/2026-12-05-document-management-system.md) | accepted | Extends the 2026-12-04 SAD decision (TRD directory form; living PRD; archive policy). |
| 2026-12-05 | The injection manifest converges to worklog-record selection (`.osp/context/manifests/<id>.json`, parallel `worklog` selectors, cap 20); the `reads` field is deleted; worklog entries are the preferred context channel. | [ADR 2026-12-05 worklog-first injection](../adr/2026-12-05-worklog-first-injection.md) | accepted | Amends the 2026-12-05 role package ADR (reads manifest, cap 16). |
| 2026-12-05 | Refactor is the sixth user-facing workflow: behavior-preserving delivery, two lanes, one Refactor Spec with expand-contract tickets, client target + acceptance. | [ADR 2026-12-05 refactor](../adr/2026-12-05-refactor-as-sixth-workflow.md) | accepted | Amends the five-type count in the 2026-12-03 five-workflow split. |
| 2026-12-05 | The role package is SOUL.md (persona) + role.toml (machine config) + SKILL.md; briefs embed SOUL-first; the AM injects context via `.osp/context/reads/<id>.json` (cap 16) and repeatable `--context`. | [ADR 2026-12-05 role package](../adr/2026-12-05-role-package-soul-and-context-injection.md) | superseded by [2026-12-13 role package](../adr/2026-12-13-role-package-two-files.md) | — |
| 2026-12-05 | Roundtable triggers are suggestion-tier (must-propose) with evidence discipline; meeting minutes become a durable document type at `docs/meetings/`. | [ADR 2026-12-05 roundtable and minutes](../adr/2026-12-05-roundtable-and-minutes.md) | accepted | Amends the "no new artifact types" constraint of the 2026-12-03 decision-support ADR. |
| 2026-12-04 | The SAD is the current top-level architecture truth; TRDs become per-change technical requirements; the latest decision wins; SAD updates are release-gated. | [ADR 2026-12-04](../adr/2026-12-04-sad-as-top-level-architecture.md) | accepted | Replaces the project-level TRD-as-top-level practice (no single ADR superseded). |
| 2026-12-03 | Architecture and Algorithm decision tickets require a plain-language decision brief written before the ticket. | [ADR 2026-12-03 decision support](../adr/2026-12-03-decision-support-and-teaching-layer.md) | accepted (amended 2026-12-05: minutes doc type) | — |
| 2026-12-03 | Review stage, stage PRs, and Conventional Commit conventions. | [ADR 2026-12-03 review/PR/commit](../adr/2026-12-03-review-pr-commit-conventions.md) | accepted | — |
| 2026-12-03 | T-large architecture lane uses phase skill contracts and a single SAD/change-TRD writer. | [ADR 2026-12-03 T-large architecture lane](../adr/2026-12-03-t-large-architecture-lane-skills.md) | accepted (amended 2026-12-05 for SAD alignment) | — |
| 2026-12-03 | OSP Workflow splits into five user-facing type workflows. | [ADR 2026-12-03 five workflow split](../adr/2026-12-03-five-workflow-split.md) | accepted (amended 2026-12-05: sixth refactor type; 2026-12-06: seventh MVP type) | — |
| 2026-12-03 | Bug debug discipline: diagnosis loop, evidence, escalation. | [ADR 2026-12-03 bug debug discipline](../adr/2026-12-03-bug-debug-discipline.md) | accepted | — |
| 2026-12-03 | Bug route: two lanes, repro-first, explicit handoffs. | [ADR 2026-12-03 bug route](../adr/2026-12-03-bug-route-structure.md) | accepted | — |
| 2026-12-03 | Experiment route: two lanes, pre-registered evidence, parent-covered budgets. | [ADR 2026-12-03 experiment route](../adr/2026-12-03-experiment-route-structure.md) | accepted | — |
| 2026-12-02 | The Account Manager is the single account entry, scheduler, and state holder; attention is ticketed. | [ADR 2026-12-02 AM](../adr/2026-12-02-am-account-manager.md) | accepted | — |
| 2026-12-02 | Feature route: one AM entry, two lanes, shared gates. | [ADR 2026-12-02 feature route](../adr/2026-12-02-feature-route-structure.md) | accepted | — |
| 2026-12-01 | Remove the OSP runtime and terminal CLI; gates move to Git hooks. | [ADR 2026-12-01 remove runtime CLI](../adr/2026-12-01-remove-runtime-cli.md) | historical record (in force) | — |
| 2026-12-01 | Remove the OSP console; keep roles, skills, worklogs, gates, and docs. | [ADR 2026-12-01 remove console](../adr/2026-12-01-remove-console.md) | historical record (in force) | — |
| 2026-12-01 | OSP is a governance layer after Orca, not an orchestrator. | [ADR 2026-12-01 scope after Orca](../adr/2026-12-01-osp-scope-after-orca.md) | historical record (in force) | — |
| 2026-12-01 | Split module analysis into the external TopoCodology project. | [ADR 2026-12-01 module analysis split](../adr/2026-12-01-module-analysis-split.md) | historical record (in force) | — |
| 2026-11-03 | Role identity, display renames, and worklog inheritance. | [ADR 2026-11-03 role identity](../adr/2026-11-03-role-identity-and-rename.md) | historical record (in force) | — |
| 2026-11-01 | In-place managed reinstall with a sibling backup. | [ADR 2026-11-01 reinstall](../adr/2026-11-01-in-place-managed-reinstall-with-backup.md) | historical record (in force) | — |
| 2026-10-31 | Managed clean install and post-copy `uv venv`. | [ADR 2026-10-31 managed install](../adr/2026-10-31-managed-clean-install-and-post-copy-uv-venv.md) | historical record | Superseded by the 2026-11-01 reinstall decision. |
| 2026-10-30 | Install surface and agent plugin. | [ADR 2026-10-30 install surface](../adr/2026-10-30-install-surface-and-agent-plugin.md) | historical record (in force) | — |
| 2026-10-30 | Native capability routing preserves host skills and MCP tools. | [ADR 2026-10-30 native capability routing](../adr/2026-10-30-native-capability-routing.md) | historical record (in force) | — |
| 2026-10-29 | Plugin package: skills-only source, one generated multi-agent tree. | [ADR 2026-10-29 plugin package](../adr/2026-10-29-plugin-package-multi-agent.md) | historical record (in force) | — |
| 2026-10-29 | OSP scope after the Trae capability review. | [ADR 2026-10-29 scope after Trae review](../adr/2026-10-29-osp-scope-after-trae-review.md) | historical record | Superseded in part by later scope decisions. |
| 2026-10-28 | A machine-level runtime serves many projects. | [ADR 2026-10-28 machine runtime](../adr/2026-10-28-machine-runtime-multi-project.md) | historical record | Superseded by the 2026-12-01 runtime removal. |
| 2026-10-28 | A per-user offline Windows installer and `osp` CLI. | [ADR 2026-10-28 installer/CLI](../adr/2026-10-28-windows-installer-and-osp-cli.md) | historical record | Superseded by the 2026-12-01 runtime removal. |
| 2026-10-27 | Role files stay canonical; a local server indexes them and records work. | [ADR 2026-10-27 role database/server](../adr/2026-10-27-role-system-database-and-server.md) | historical record | Superseded by the 2026-12-01 runtime removal. |
| 2026-10-23 | Kanban as a durable, gated board. | [ADR 2026-10-23 kanban](../adr/2026-10-23-kanban-board.md) | historical record (in force) | — |
| 2026-10-23 | Module evaluation metrics (MQ / TurboMQ / MoJoFM). | [ADR 2026-10-23 module metrics](../adr/2026-10-23-module-eval-metrics.md) | historical record | Moved to TopoCodology. |
| 2026-10-23 | Import-level graph decomposition as L0.5. | [ADR 2026-10-23 import graph](../adr/2026-10-23-import-graph-l05.md) | historical record | Moved to TopoCodology. |
| 2026-10-22 | Role cards are canonical package content. | [ADR 2026-10-22 role cards](../adr/2026-10-22-role-cards-canonical.md) | historical record (in force) | — |
| 2026-10-22 | Docs-first evolution repath. | [ADR 2026-10-22 docs-first](../adr/2026-10-22-docs-first-evolution-repath.md) | historical record (in force) | — |

Older ADRs without a `status` line are historical records. They remain in force
unless a later decision above (or a later ADR) supersedes them. The absence of a
status line does not make them current over a newer decision.

## Full ADR index

| ADR | Status |
|---|---|
| [2026-12-17 slice terminology](../adr/2026-12-17-slice-terminology.md) | accepted |
| [2026-12-17 register osp-dispatch](../adr/2026-12-17-register-osp-dispatch-skill.md) | accepted |
| [2026-12-17 retire prose-pinning tests](../adr/2026-12-17-retire-prose-pinning-tests.md) | accepted |
| [2026-12-16 Orca-only transport](../adr/2026-12-16-orca-only-transport.md) | accepted |
| [2026-12-16 osp-workflow theme reorganization](../adr/2026-12-16-osp-workflow-theme-reorganization.md) | accepted |
| [2026-12-16 osp-tickets decomposition skill](../adr/2026-12-16-osp-tickets-decomposition-skill.md) | accepted |
| [2026-12-11 Skill surface phase consolidation](../adr/2026-12-11-skill-surface-phase-consolidation.md) | accepted |
| [2026-12-07 Skill surface and capability routing](../adr/2026-12-07-skill-surface-and-external-tool-boundary.md) | accepted |
| [2026-12-07 One OSP bundle, installed by each host](../adr/2026-12-07-plugin-installation.md) | accepted |
| [2026-12-06 MVP as the seventh workflow](../adr/2026-12-06-mvp-as-seventh-workflow.md) | accepted |
| [2026-12-06 Code naming conventions](../adr/2026-12-06-code-naming-conventions.md) | accepted |
| [2026-12-06 Worklog schema v2 and the osp-worklog skill](../adr/2026-12-06-worklog-schema-and-skill.md) | accepted |
| [2026-12-05 Document management system](../adr/2026-12-05-document-management-system.md) | accepted |
| [2026-12-05 Worklog-first injection and manifest convergence](../adr/2026-12-05-worklog-first-injection.md) | accepted |
| [2026-12-05 Refactor as the sixth workflow](../adr/2026-12-05-refactor-as-sixth-workflow.md) | accepted |
| [2026-12-05 Role package SOUL and context injection](../adr/2026-12-05-role-package-soul-and-context-injection.md) | accepted |
| [2026-12-05 Roundtable and meeting minutes](../adr/2026-12-05-roundtable-and-minutes.md) | accepted |
| [2026-12-04 SAD as the top-level architecture document](../adr/2026-12-04-sad-as-top-level-architecture.md) | accepted |
| [2026-12-03 Decision-support and teaching layer](../adr/2026-12-03-decision-support-and-teaching-layer.md) | accepted |
| [2026-12-03 Review, PR, and commit conventions](../adr/2026-12-03-review-pr-commit-conventions.md) | accepted |
| [2026-12-03 T-large architecture lane skills](../adr/2026-12-03-t-large-architecture-lane-skills.md) | accepted |
| [2026-12-03 Five workflow split](../adr/2026-12-03-five-workflow-split.md) | accepted |
| [2026-12-03 Bug debug discipline](../adr/2026-12-03-bug-debug-discipline.md) | accepted |
| [2026-12-03 Bug route structure](../adr/2026-12-03-bug-route-structure.md) | accepted |
| [2026-12-03 Experiment route structure](../adr/2026-12-03-experiment-route-structure.md) | accepted |
| [2026-12-02 AM and attention protocol](../adr/2026-12-02-am-account-manager.md) | accepted |
| [2026-12-02 Feature route structure](../adr/2026-12-02-feature-route-structure.md) | accepted |
| [2026-12-01 Remove the runtime and terminal CLI](../adr/2026-12-01-remove-runtime-cli.md) | historical (in force) |
| [2026-12-01 Remove the console](../adr/2026-12-01-remove-console.md) | historical (in force) |
| [2026-12-01 OSP scope after Orca](../adr/2026-12-01-osp-scope-after-orca.md) | historical (in force) |
| [2026-12-01 Module analysis split](../adr/2026-12-01-module-analysis-split.md) | historical (in force) |
| [2026-11-03 Role identity and rename](../adr/2026-11-03-role-identity-and-rename.md) | historical (in force) |
| [2026-11-01 In-place managed reinstall](../adr/2026-11-01-in-place-managed-reinstall-with-backup.md) | historical (in force) |
| [2026-10-31 Managed clean install](../adr/2026-10-31-managed-clean-install-and-post-copy-uv-venv.md) | historical (superseded) |
| [2026-10-30 Install surface and agent plugin](../adr/2026-10-30-install-surface-and-agent-plugin.md) | historical (in force) |
| [2026-10-30 Native capability routing](../adr/2026-10-30-native-capability-routing.md) | historical (in force) |
| [2026-10-29 Plugin package](../adr/2026-10-29-plugin-package-multi-agent.md) | historical (in force) |
| [2026-10-29 Scope after Trae review](../adr/2026-10-29-osp-scope-after-trae-review.md) | historical |
| [2026-10-28 Machine runtime](../adr/2026-10-28-machine-runtime-multi-project.md) | historical (superseded) |
| [2026-10-28 Windows installer and CLI](../adr/2026-10-28-windows-installer-and-osp-cli.md) | historical (superseded) |
| [2026-10-27 Role database and server](../adr/2026-10-27-role-system-database-and-server.md) | historical (superseded) |
| [2026-10-23 Kanban board](../adr/2026-10-23-kanban-board.md) | historical (in force) |
| [2026-10-23 Module evaluation metrics](../adr/2026-10-23-module-eval-metrics.md) | historical (moved to TopoCodology) |
| [2026-10-23 Import-level graph decomposition](../adr/2026-10-23-import-graph-l05.md) | historical (moved to TopoCodology) |
| [2026-10-22 Role cards canonical](../adr/2026-10-22-role-cards-canonical.md) | historical (in force) |
| [2026-10-22 Docs-first evolution repath](../adr/2026-10-22-docs-first-evolution-repath.md) | historical (in force) |

## Current top-level decision

The SAD replaces the project-level TRD as the architecture entry point. The
current document hierarchy is:

```text
SAD (current architecture)
  ├─ ADR (latest decisions; wins on conflict)
  ├─ change TRD (technical requirements for one change)
  ├─ Spec (acceptance and evidence)
  └─ PRD (product intent and phases)
```

The SAD is not a `primary_doc`. A manual architecture decision uses an ADR; a
work item's primary document is its Spec, and the SAD is updated at write-back.

## How to add or change a decision

1. Write an ADR under `docs/adr/` (template: `templates/adr/adr.md`) or a dated
   decision-log entry here. State context, decision, alternatives, and
   consequences.
2. Get human acceptance; set `status: accepted` and, when needed,
   `supersedes: <ADR path or id>`.
3. Update the affected SAD views and this decision log in the same work item.
4. Rebuild the docs index; run `python scripts/osp_sad_check.py` if the version
   pair moved.
5. Do not rewrite a decided ADR; supersede it.

## Decision quality checks

- The decision is falsifiable: it states what would prove it wrong.
- Alternatives and consequences are recorded, not implied.
- The blast radius is named: which views, scripts, roles, or skills change.
- The decision log and the SAD agree on the current answer.
- A one-way door has an explicit rollback or containment plan.
