# Kanban — cross-session task pool

> Machine-maintained by /osp-board; do not hand-edit statuses.
> Statuses: backlog | doing | blocked | parked | done. A done move is gated on
> the primary document's unchecked criteria (legacy rows keep the Spec rule);
> a non-legacy row without a primary document is refused.

| id | task | type | status | primary_doc | updated | note | parent |
|---|---|---|---|---|---|---|---|
| K67 | Document management system — osp-doc upgrade, template taxonomy, TRD chapters | architecture | done | docs/specs/2026-12-05-doc-management-skill.md | 2026-12-06T11:58:00 | satisfied 4856fef..0107835; accepted 2026-12-05-document-management-system |  |
| K68 | Worklog schema v2 and the dedicated osp-worklog skill | feature | done | docs/specs/2026-12-06-worklog-skill.md | 2026-12-06T11:58:00 | satisfied 68c8ed4..411394e; accepted 2026-12-06-worklog-schema-and-skill |  |
| K1 | Lightweight kanban (cross-session task pool) | legacy | done | docs/specs/2026-10-23-lightweight-kanban.md | 2026-12-01T10:32:57 |  |  |
| K2 | Fix osp_graph Regenerate hint (script-relative) | legacy | done |  | 2026-10-23T14:50:23 |  |  |
| K3 | Role system M1 — roles, database, API, roleloader | legacy | done | docs/specs/2026-10-27-role-system-m1.md | 2026-10-27T18:49:07 |  |  |
| K4 | Role system M2 — TypeScript console (profiles, work logs, constellation, modules) | legacy | done | docs/specs/2026-10-27-role-system-m2.md | 2026-10-27T23:40:17 |  |  |
| K5 | Role system M3 — workflow role dispatch + commit gate | legacy | done | docs/specs/2026-10-27-role-system-m3.md | 2026-10-27T23:53:49 |  |  |
| K6 | Role system M4 — kanban in the local server | legacy | done | docs/specs/2026-10-28-role-system-m4.md | 2026-10-28T00:55:22 |  |  |
| K7 | Role system M5 — machine runtime, multi-project, installer | legacy | done | docs/specs/2026-10-28-role-system-m5.md | 2026-10-28T08:43:22 |  |  |
| K8 | Role system M6 — Windows installer, offline payload, osp CLI | legacy | done | docs/specs/2026-10-28-role-system-m6.md | 2026-10-28T12:15:28 |  |  |
| K9 | Installer — data-dir startup and no .trae payload | legacy | done |  | 2026-10-28T13:10:24 |  |  |
| K10 | Plugin architecture refactor — commands to skills + multi-agent package | legacy | done | docs/specs/2026-10-29-plugin-architecture-refactor.md | 2026-10-29T17:54:53 |  |  |
| K11 | OSP necessity vs Trae native capabilities | legacy | done | docs/specs/2026-10-29-osp-necessity-vs-trae.md | 2026-10-29T21:05:11 |  |  |
| K12 | Necessity report revision — author feedback | legacy | done | docs/specs/2026-10-29-osp-necessity-vs-trae.md | 2026-10-29T21:39:31 |  |  |
| K13 | Fix silent hook failure — anchor command, log errors, post-deploy verify | legacy | done |  | 2026-11-03T16:36:49 |  |  |
| K14 | Native capability routing — preserve Trae skills, plugins, and MCP | legacy | done | docs/specs/2026-10-30-native-capability-routing.md | 2026-10-30T11:34:24 |  |  |
| K15 | osp-init — bootstrap kanban when missing, lock capability rescan (T-small) | legacy | done | .osp/plan.md | 2026-10-30T13:44:00 |  |  |
| K16 | Fix roleloader serve runtime discovery + OSP-first skill commands (bug line, T-small) | legacy | done | .osp/plan.md | 2026-10-30T15:29:02 |  |  |
| K17 | roleloader serve tolerates an unwritable pid file and never hangs on error (follow-up of K16) | legacy | done | .osp/plan.md | 2026-10-30T15:39:12 |  |  |
| K18 | Install surface slimming + runtime osp hook + user-level agent plugin 0.1.3 | legacy | done | docs/specs/2026-10-30-install-surface-and-agent-plugin.md | 2026-10-30T18:32:13 |  |  |
| K19 | Fix osp install hooks-backup PermissionError | legacy | done | .osp/plan.md | 2026-10-31T09:55:07 |  |  |
| K20 | Remediate full-history review findings F01-F48 | legacy | done | docs/specs/2026-10-31-review-findings-remediation.md | 2026-11-01T03:13:37 |  |  |
| K21 | Foreground serve + ask-before-stop in the workflow skill | legacy | done | docs/specs/2026-10-31-foreground-serve-and-stop-consent.md | 2026-10-31T19:01:50 |  |  |
| K22 | Replace install-root rename with in-place managed reinstall and backup recovery | legacy | done | docs/specs/2026-11-01-in-place-managed-reinstall-with-backup.md | 2026-11-01T09:46:10 |  |  |
| K23 | Preserve Trae agent CLI and add OSP 0.2.0 version command | legacy | done | docs/specs/2026-11-01-agent-option-and-version-command.md | 2026-11-01T11:09:49 |  |  |
| K24 | Update OSP skills for dynamic version and Trae guidance | legacy | done |  | 2026-11-01T11:47:24 |  |  |
| K25 | Fix hook verification encoding and null stdout handling | legacy | done |  | 2026-11-01T12:48:57 |  |  |
| K26 | Role lifecycle - display rename, new roles, log inheritance, phase-2 id migration design | legacy | done | docs/specs/2026-11-03-role-lifecycle.md | 2026-11-03T15:45:37 |  |  |
| K27 | Role-id migration tool - server transaction + API, CLI rename-role with backup and ledger move, tests, docs | legacy | done | docs/specs/2026-11-03-role-id-migration.md | 2026-11-03T17:33:05 |  |  |
| K28 | Rename role ids analyst->b-analyst and osp-analyst->r-analyst with live reference updates | legacy | done | .osp/plan.md | 2026-12-01T10:57:14 |  |  |
| K29 | Consolidate OSP scope - governance layer ADR (remove dispatch, parallel plan, console board) | legacy | done | .osp/plan.md | 2026-12-01T12:02:41 |  |  |
| K30 | Remove OSP dispatch and console board; keep file-based gate; add session key | legacy | done | docs/specs/2026-12-01-remove-dispatch-and-console-board.md | 2026-12-01T17:47:50 |  |  |
| K31 | Convert skill CLI examples to osp umbrella verbs and add init/graph/eval/bootstrap delegation | legacy | done | .osp/plan.md | 2026-12-01T16:44:51 |  |  |
| K32 | Fix stale role-server port 6666 -> 6677 in skill docs | legacy | done | .osp/plan.md | 2026-12-01T16:53:36 |  |  |
| K33 | Add missing ?project to retrospective work-log API calls | legacy | done | .osp/plan.md | 2026-12-01T17:10:33 |  |  |
| K34 | Split module analysis into TopoCodology (graph/eval, Modules view, API, skills) | legacy | done | docs/specs/2026-12-01-module-analysis-split.md | 2026-12-01T21:00:32 |  |  |
| K35 | Remove the OSP console; keep roles, skills, work logs, gates, and docs pipeline | legacy | done | docs/specs/2026-12-01-remove-console.md | 2026-12-01T21:24:58 |  |  |
| K36 | Remove the OSP runtime and terminal CLI; move gates to hooks | legacy | done | docs/specs/2026-12-01-remove-runtime-cli.md | 2026-12-01T22:02:55 |  |  |
| K37 | Workflow Phase 1 - file contracts and migration | feature | done | docs/specs/2026-12-02-workflow-phase-1-file-contracts.md | 2026-12-02T15:42:20 |  |  |
| K38 | Workflow Phase 2 - AM and attention protocol (L0) | feature | done | docs/specs/2026-12-02-workflow-phase-2-am-attention.md | 2026-12-02T15:59:45 |  |  |
| K39 | AM account-manager and attention protocol decision | architecture | done | docs/adr/2026-12-02-am-account-manager.md | 2026-12-02T15:59:06 |  |  |
| K40 | Role package self-references use .osp/roles | bug | done |  | 2026-12-02T15:59:05 |  |  |
| K41 | Workflow Phase 3 - Orca execution L1 | feature | done | docs/specs/2026-12-02-workflow-phase-3-orca-execution.md | 2026-12-02T16:58:02 |  |  |
| K42 | Feature route structure decision | architecture | done | docs/adr/2026-12-02-feature-route-structure.md | 2026-12-02T16:40:18 |  |  |
| K43 | Feature route implementation | feature | done | docs/specs/2026-12-02-feature-route-implementation.md | 2026-12-02T16:55:14 |  |  |
| K44 | Workflow Phase 4 - Algorithm, experiment, and global attention ledger | feature | done | docs/specs/2026-12-02-workflow-phase-4-algorithm-experiment-attention-ledger.md | 2026-12-02T19:36:31 |  |  |
| K45 | Problem definition stage design | feature | done | docs/specs/2026-12-02-problem-definition-stage-design.md | 2026-12-02T19:31:25 |  |  |
| K46 | Workflow Phase 5 - watchdog, metrics, and cleanup | feature | done | docs/specs/2026-12-02-workflow-phase-5-watchdog-metrics-cleanup.md | 2026-12-02T20:02:57 |  |  |
| K47 | Architecture design stage design | feature | done | docs/specs/2026-12-02-architecture-design-stage-design.md | 2026-12-02T20:11:28 |  |  |
| K48 | Implementation stage design | feature | done | docs/specs/2026-12-03-implementation-stage-design.md | 2026-12-03T09:22:16 |  |  |
| K49 | Five workflow split | feature | done | docs/specs/2026-12-03-five-workflow-split-implementation.md | 2026-12-03T10:35:56 |  |  |
| K50 | Bug route structure decision | architecture | done | docs/adr/2026-12-03-bug-route-structure.md | 2026-12-03T11:21:55 |  |  |
| K51 | Bug route implementation | feature | doing | docs/specs/2026-12-03-bug-route-implementation.md | 2026-12-03T11:21:55 |  |  |
| K52 | Review, PR, and commit conventions | feature | done | docs/specs/2026-12-03-review-pr-commit-conventions-implementation.md | 2026-12-03T14:58:48 |  |  |
| K53 | Bug debug discipline decision | architecture | done | docs/adr/2026-12-03-bug-debug-discipline.md | 2026-12-03T15:11:22 |  |  |
| K54 | Bug debug discipline implementation | feature | doing | docs/specs/2026-12-03-bug-debug-discipline-implementation.md | 2026-12-03T15:11:23 |  |  |
| K55 | Experiment route structure decision | architecture | done | docs/adr/2026-12-03-experiment-route-structure.md | 2026-12-03T16:32:55 |  |  |
| K56 | Experiment route implementation | feature | done | docs/specs/2026-12-03-experiment-route-implementation.md | 2026-12-03T16:32:56 | merge=f8557d2 |  |
| K57 | Decision-support and teaching layer decision | architecture | done | docs/adr/2026-12-03-decision-support-and-teaching-layer.md | 2026-12-03T19:51:16 |  |  |
| K58 | Architecture and Algorithm route deepening implementation | feature | done | docs/specs/2026-12-03-architecture-algorithm-route-deepening.md | 2026-12-03T19:51:16 |  |  |
| K59 | T-large architecture lane skill contracts decision | architecture | done | docs/adr/2026-12-03-t-large-architecture-lane-skills.md | 2026-12-04T12:48:10 |  |  |
| K60 | T-large architecture lane skills implementation | feature | done | docs/specs/2026-12-03-t-large-architecture-lane-skills.md | 2026-12-05T10:00:59 |  |  |
| K61 | SAD introduction - top-level software architecture document | feature | done | docs/specs/2026-12-04-sad-introduction-design.md | 2026-12-04T16:20:44 |  |  |
| K62 | Roundtable triggers and meeting minutes decision | architecture | done | docs/adr/2026-12-05-roundtable-and-minutes.md | 2026-12-05T13:10:00 | accepted c6fe1ca |  |
| K63 | Roundtable and minutes implementation | feature | done | docs/specs/2026-12-05-roundtable-minutes-implementation.md | 2026-12-05T13:10:00 | satisfied 754ffe5..4e9ea79 |  |
| K64 | Role package slimming and context injection | feature | done | docs/specs/2026-12-05-role-package-slimming.md | 2026-12-05T11:20:00 | accepted 64d0b03..f4ea596 |  |
| K65 | Worklog-first context injection | feature | done | docs/specs/2026-12-05-worklog-first-injection.md | 2026-12-05T18:40:00 | accepted 6acd46e..f539b8d |  |
| K69 | Refactor sixth workflow decision | architecture | done | docs/adr/2026-12-05-refactor-as-sixth-workflow.md | 2026-12-05T11:32:58 |  |  |
| K79 | Merge osp-architect into architect | feature | done | docs/specs/2026-12-07-merge-osp-architect.md | 2026-12-07T10:00:00 | accepted de9abe4 |  |
| K80 | Remove stale plugin/ entry from architecture.md | bug | done | none — T-small, one-line context fix | 2026-12-07T15:00:00 | accepted; deferred finding of K79 review |  |
| K81 | Delete legacy roles.db and its cleanup opt-in | feature | done | none — T-small, verified dead code + client decision | 2026-12-07T15:30:00 | accepted; SAD 11 D2 resolved, decision log recorded |  |
| K82 | Add the ui-designer role | feature | done | docs/specs/2026-12-07-ui-designer-role.md | 2026-12-07T16:00:00 | accepted efdd481 |  |
| K83 | Give personal names to the four function-named roles | feature | done | none — T-small, naming-only package edits | 2026-12-07T16:30:00 | accepted; Grace/Kent/Ivar/Ray per client confirmation done=92774fd |  |
| K66 | Refactor workflow implementation | feature | done | docs/specs/2026-12-05-refactor-workflow-design.md | 2026-12-05T11:32:58 |  |  |
| K70 | osp-help beginner usage guide | feature | done | docs/specs/2026-12-06-osp-help-beginner-guide.md | 2026-12-06T18:40:27 |  |  |
| K71 | MVP workflow - seventh type, greenfield design and delivery | feature | done | docs/specs/2026-12-06-mvp-workflow-design.md | 2026-12-06T19:14:40 |  |  |
| K72 | Fix osp_board.py rejects the refactor type | bug | done | docs/specs/2026-12-06-refactor-board-type.md | 2026-12-06T19:46:56 |  |  |
| K73 | osp-init v2 — integrity checker, safe paths, never-fail degradation | feature | done | docs/specs/2026-12-06-osp-init-spec-v2.md | 2026-12-06T16:01:14 |  |  |
| K74 | Plugin installation — one OSP bundle across coding agents | feature | done | docs/specs/2026-12-07-plugin-installation.md | 2026-12-07T12:13:49 | merge=a1834185704f |  |
| K75 | OSP_ROOT path contract | feature | done | docs/specs/2026-12-07-osp-root-path-contract.md | 2026-12-07T11:39:22 |  | K74 |
| K76 | Host manifest matrix | feature | done | docs/specs/2026-12-07-host-manifest-matrix.md | 2026-12-07T11:48:45 |  | K74 |
| K77 | Installer native scopes and hooks | feature | done | docs/specs/2026-12-07-installer-native-scopes.md | 2026-12-07T12:01:42 |  | K74 |
| K78 | Legacy migration and release verification | feature | done | docs/specs/2026-12-07-legacy-migration-verification.md | 2026-12-07T12:10:06 |  | K74 |
| K83 | Framing gate Q&A card fix | feature | done | docs/specs/2026-12-07-framing-gate-card-fix.md | 2026-12-07T16:08:48 |  |  |
| K84 | Skill surface audit vs external agent-coding tools (repo slimming boundary) | architecture | done | docs/adr/2026-12-07-skill-surface-and-external-tool-boundary.md | 2026-12-07T18:58:43 |  |  |
| K85 | Capability routing — code_intelligence/Serena minimal slice | feature | done | docs/specs/2026-12-07-capability-routing-minimal.md | 2026-12-07T20:21:58 |  | K84 |
| K86 | Direct client Q&A by the owning role | feature | done | docs/specs/2026-12-08-direct-client-qa.md | 2026-12-08T18:23:20 |  |  |
| K87 | Default client interaction to direct | feature | done | docs/specs/2026-12-08-default-direct.md | 2026-12-08T19:44:25 |  |  |
| K88 | T-medium requirement/architecture convergence — stop the AM cross-role document-sync loop | bug | done | docs/specs/2026-12-08-t-medium-doc-convergence.md | 2026-12-08T21:30:00 | merge=2cf980705753 |  |
| K89 | Orca worker worktrees must stay on the repository drive | bug | done | .osp/plan.md | 2026-12-08T21:41:31 | merge=8489dcf2e0b0 |  |
| K90 | AM dispatch norm: working directory first, one child branch per bot session | feature | done | docs/specs/2026-12-08-am-dispatch-branch-session.md | 2026-12-08T22:11:05 | merge=1cdcfcc55413 |  |
| K91 | Direct mode: AM hands off to the owning bot and stops on handoff failure | bug | done | docs/specs/2026-12-09-am-direct-bot-handoff.md | 2026-12-09T04:25:24 | merge=f6c3fc03a46e |  |
| K92 | Merge the r-analyst role into pm and delete r-analyst | feature | done | docs/specs/2026-12-09-merge-r-analyst-into-pm.md | 2026-12-09T09:00:00 | done=c7a3353 |  |
| K93 | PM foreground in relay; AM duties and worktree ownership | feature | done | docs/specs/2026-12-09-pm-front-relay.md | 2026-12-09T20:47:40 |  |  |
| K94 | Orca-native placement and the placement self-check | feature | done | docs/specs/2026-12-10-orca-native-placement-self-check.md | 2026-12-10T10:30:00 | done=516b58e |  |
| K95 | Super-Agent worker layer: two-layer role contract, one worktree, PM-controlled commits | feature | done | docs/specs/2026-12-10-super-agent-worker-layer.md | 2026-12-10T21:00:39 | done=43e1696 |  |
| K96 | Serena code-intelligence skill: symbol-level navigation before broad file reads | feature | done | docs/specs/2026-12-10-serena-code-intelligence-skill.md | 2026-12-10T21:42:29 |  |  |
| K97 | Grill minimum rounds and frontier census | feature | backlog | docs/specs/2026-12-10-grill-minimum.md | 2026-12-10T22:10:37 |  |  |
| K98 | Extensibility: interface for software-engineering discipline skills | feature | done | docs/specs/2026-12-10-osp-extension-interface.md | 2026-12-10T22:34:34 |  |  |
| K99 | Rename the recorded project path label Work dir: to Project dir: | bug | done | .osp/plan.md | 2026-12-11T11:09:10 |  |  |
| K100 | PM SKILL mode split: Common / Direct / Relay | refactor | done | docs/specs/2026-12-11-pm-mode-split.md | 2026-12-11T12:00:00 | done=e38d2d9 |  |
| K102 | Unify shipped version at 0.4.2 across manifests, docs, and tests | bug | done | .osp/plan.md | 2026-12-11T15:21 | redo of the discarded K102; done=88e0262 |  |
| K103 | Consolidate the skill surface by phase (59 -> 29 registered skills) | refactor | done | docs/specs/2026-12-11-skill-surface-phase-consolidation.md | 2026-12-11T22:10:08 |  |  |
| K104 | Slim skill specs to the five-section surface | refactor | done | docs/specs/2026-12-11-skill-spec-slimming.md | 2026-12-11T22:38:14 |  |  |
| K105 | Add term lookup to the osp-why explanation channel | feature | done | docs/specs/2026-12-11-osp-why-term-lookup.md | 2026-12-11T22:46:52 |  |  |
| K106 | Slim the role surface to eight roles | refactor | done | docs/specs/2026-12-11-role-surface-slimming.md | 2026-12-11T23:16:20 |  |  |
| K107 | Re-register osp-attention and osp-watchdog as skills | feature | done | docs/specs/2026-12-12-reregister-attention-and-watchdog.md | 2026-12-12T08:35:54 |  |  |
| K108 | Remove relay/direct modes and keep the Orca adapter | feature | done | docs/specs/2026-12-12-orca-only-adapter.md | 2026-12-12T09:04:39 |  |  |
| K109 | Rebuild the document-skill surface by document type | architecture | done | docs/adr/2026-12-12-document-system-type-skills.md | 2026-12-12T11:48:32 |  |  |
| K110 | Rebuild the document-skill surface by type | architecture | done | docs/adr/2026-12-12-document-system-type-skills.md | 2026-12-12T11:59:05 |  |  |
| K111 | Migrate the PRD to the phase model | refactor | done | docs/adr/2026-12-12-document-system-type-skills.md | 2026-12-12T14:49:59 |  |  |
| K112 | Narrow the TRD trigger and retire the Plan type | refactor | done | docs/adr/2026-12-12-document-system-type-skills.md | 2026-12-12T14:50:00 |  |  |
| K113 | Trim the osp-correct-course reference | refactor | done | docs/adr/2026-12-12-document-system-type-skills.md | 2026-12-12T15:19:48 |  |  |
| K114 | Rebuild problem definition as brainstorm, grill, repeat | refactor | done | docs/adr/2026-12-12-document-system-type-skills.md | 2026-12-12T16:10:38 |  |  |
| K115 | Number the grill questions and rename the need-you marker | refactor | done | docs/adr/2026-12-12-document-system-type-skills.md | 2026-12-12T16:15:40 |  |  |
| K116 | Trigger PRD and TRD on confirmed problem definition | refactor | done | docs/adr/2026-12-12-document-system-type-skills.md | 2026-12-12T16:21:40 |  |  |
| K117 | Require a major technical-route change for a TRD | refactor | done | docs/adr/2026-12-12-document-system-type-skills.md | 2026-12-12T16:30:44 |  |  |
| K118 | Register osp-receive-review as its own skill | refactor | done | docs/adr/2026-12-12-document-system-type-skills.md | 2026-12-12T16:37:49 |  |  |
| K119 | Merge old-school-programming into osp-build and delete the skill | refactor | done | docs/adr/2026-12-12-document-system-type-skills.md | 2026-12-12T16:54:48 |  |  |
| K120 | Retire role.toml and move role skills into SOUL.md | architecture | done | docs/adr/2026-12-13-role-package-two-files.md | 2026-12-13T11:19:17 |  |  |
| K121 | Deduplicate role SKILL.md against SOUL.md | architecture | done | docs/adr/2026-12-13-role-package-two-files.md | 2026-12-13T13:58:04 |  |  |
| K122 | Drop YAML front matter from skill references | architecture | done | docs/adr/2026-12-11-skill-surface-phase-consolidation.md | 2026-12-13T14:33:56 |  |  |
| K123 | Bump the shipped version to 0.5.0 and sync version surfaces | bug | done | .osp/plan.md | 2026-12-13T14:43:27 |  |  |
| K124 | Retire the declarative extension interface | architecture | done | docs/adr/2026-12-15-retire-extension-interface.md | 2026-12-15T16:37:24 |  |  |
| K125 | State one session window per work item and pin --chat new in handoffs | bug | done | .osp/plan.md | 2026-12-16T10:54 |  |  |
| K126 | Make Orca the only execution transport and remove L0/L1 mode wording | architecture | done | docs/adr/2026-12-16-orca-only-transport.md | 2026-12-16T14:57:08 |  |  |
| K127 | Remove dead role-server ignore rules from .gitignore | feature | done | none — T-small, dead-rule removal + client decision | 2026-12-16T15:26:31 | check-ignore verified; cleanup tests 4 passed |  |
| K128 | Untrack the stale bootstrap contract and ignore .osp/bootstrap/ | feature | done | none — T-small, stale derived-cache untracking + client decision | 2026-12-16T15:40:19 | check-ignore verified; cleanup+init tests 26 passed, 1 skipped |  |
| K129 | Fix the retired /osp-bootstrap command name in the SAD deployment view | bug | done | .osp/plan.md | 2026-12-16T15:45:08 | sad check OK (15 files, 0.5.1); no stale command name left |  |
| K130 | Refresh derived context digests after K128/K129 | feature | done | none — T-small, derived-digest refresh | 2026-12-16T15:48:23 | diffs reviewed; CRLF phantom cleared; tree clean |  |
| K131 | Single-writer delivery records: ban hand edits, validate event writes, auto-derive worklog at post-commit, drift report, doc closure | feature | done | docs/specs/2026-12-16-single-writer-delivery-records.md | 2026-12-16T16:41:35 | done=df369a1 |  |
| K132 | Remove retired-role worklogs (dev, ux-designer, b-analyst) | feature | done | .osp/plan.md | 2026-12-16T16:49:44 | done=32b7a52 |  |
| K133 | osp-why term lookup: triage industry-general vs project terms before proposing a glossary delta | feature | done | docs/specs/2026-12-16-osp-why-term-triage.md | 2026-12-16T17:06:34 | done=03dff7d |  |
| K134 | osp-init provisions idempotent .gitignore ignore lines for volatile .osp state | feature | done | .osp/plan.md | 2026-12-16T17:44:18 | done=13babcf |  |
| K135 | Bump the shipped version to 0.6.0 and sync SAD/PRD version surfaces | feature | done | .osp/plan.md | 2026-12-16T19:15:36 | done=1e47b21 |  |
| K136 | Inline skill procedures into each SKILL.md and drop osp- prefixes from reference filenames | architecture | backlog |  | 2026-12-16T20:41:35 | done=a263a71 |  |
| K137 | Bump the shipped version to 0.6.1 and sync SAD/PRD version surfaces | feature | done | .osp/plan.md | 2026-12-16T20:55:23 | done=187adb2 |  |
| K138 | Prune prose rules along the enforcement ladder (dead rules, unenforced rules, single-incident rules) | feature | done | docs/adr/2026-12-16-rule-pruning-enforcement-ladder.md | 2026-12-16T21:33:20 | done=9020730 |  |
| K139 | Open Serena's full toolset except memory writes and sync the skill, docs, and tests | feature | done | .osp/plan.md | 2026-12-16T22:34:37 | done=e34a292 |  |
| K140 | Unify slice dispatch: one session per slice in the parent worktree, osp-tickets owns the rule | architecture | done | docs/adr/2026-12-16-unified-slice-dispatch.md | 2026-12-16T22:52:40 | done=8154d6b |  |
| K141 | Retire the bootstrap contract mechanism (skill recipe, script, evals, docs, tests) | feature | done | .osp/plan.md | 2026-12-16T23:15:13 | done=db88d05 |  |
| K142 | Create the full SAD in cold-start mode on any route when no SAD exists | feature | done | .osp/plan.md | 2026-12-17T00:56:09 | done=adbe8ac |  |
| K143 | Handoff carries placement: brief Working directory + cd-first self-check | bug | doing | docs/specs/2026-12-18-handoff-carries-placement.md | 2026-12-18T13:01:43 | done=5c7fa7c merge=bb1839a7b521 |  |
| K144 | Merge gate: allow trailing .osp-only state folds after the evidenced commit | bug | doing | docs/specs/2026-12-18-merge-gate-state-tail.md | 2026-12-18T14:42:07 | done=34b85a0 merge=aad9ba35df5a |  |
