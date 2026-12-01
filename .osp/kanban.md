# Kanban — cross-session task pool

> Machine-maintained by /osp-board; do not hand-edit statuses.
> Statuses: backlog | doing | blocked | done. A done move is gated on its
> Spec having every - [ ] criterion checked.

| id | task | status | spec | updated | note |
|---|---|---|---|---|---|
| K1 | Lightweight kanban (cross-session task pool) | done | docs/specs/2026-10-23-lightweight-kanban.md | 2026-12-01T10:32:57 |  |
| K2 | Fix osp_graph Regenerate hint (script-relative) | done |  | 2026-10-23T14:50:23 |  |
| K3 | Role system M1 — roles, database, API, roleloader | done | docs/specs/2026-10-27-role-system-m1.md | 2026-10-27T18:49:07 |  |
| K4 | Role system M2 — TypeScript console (profiles, work logs, constellation, modules) | done | docs/specs/2026-10-27-role-system-m2.md | 2026-10-27T23:40:17 |  |
| K5 | Role system M3 — workflow role dispatch + commit gate | done | docs/specs/2026-10-27-role-system-m3.md | 2026-10-27T23:53:49 |  |
| K6 | Role system M4 — kanban in the local server | done | docs/specs/2026-10-28-role-system-m4.md | 2026-10-28T00:55:22 |  |
| K7 | Role system M5 — machine runtime, multi-project, installer | done | docs/specs/2026-10-28-role-system-m5.md | 2026-10-28T08:43:22 |  |
| K8 | Role system M6 — Windows installer, offline payload, osp CLI | done | docs/specs/2026-10-28-role-system-m6.md | 2026-10-28T12:15:28 |  |
| K9 | Installer — data-dir startup and no .trae payload | done |  | 2026-10-28T13:10:24 |  |
| K10 | Plugin architecture refactor — commands to skills + multi-agent package | done | docs/specs/2026-10-29-plugin-architecture-refactor.md | 2026-10-29T17:54:53 |  |
| K11 | OSP necessity vs Trae native capabilities | done | docs/specs/2026-10-29-osp-necessity-vs-trae.md | 2026-10-29T21:05:11 |  |
| K12 | Necessity report revision — author feedback | done | docs/specs/2026-10-29-osp-necessity-vs-trae.md | 2026-10-29T21:39:31 |  |
| K13 | Fix silent hook failure — anchor command, log errors, post-deploy verify | done |  | 2026-11-03T16:36:49 |  |
| K14 | Native capability routing — preserve Trae skills, plugins, and MCP | done | docs/specs/2026-10-30-native-capability-routing.md | 2026-10-30T11:34:24 |  |
| K15 | osp-init — bootstrap kanban when missing, lock capability rescan (T-small) | done | .osp/plan.md | 2026-10-30T13:44:00 |  |
| K16 | Fix roleloader serve runtime discovery + OSP-first skill commands (bug line, T-small) | done | .osp/plan.md | 2026-10-30T15:29:02 |  |
| K17 | roleloader serve tolerates an unwritable pid file and never hangs on error (follow-up of K16) | done | .osp/plan.md | 2026-10-30T15:39:12 |  |
| K18 | Install surface slimming + runtime osp hook + user-level agent plugin 0.1.3 | done | docs/specs/2026-10-30-install-surface-and-agent-plugin.md | 2026-10-30T18:32:13 |  |
| K19 | Fix osp install hooks-backup PermissionError | done | .osp/plan.md | 2026-10-31T09:55:07 |  |
| K20 | Remediate full-history review findings F01-F48 | done | docs/specs/2026-10-31-review-findings-remediation.md | 2026-11-01T03:13:37 |  |
| K21 | Foreground serve + ask-before-stop in the workflow skill | done | docs/specs/2026-10-31-foreground-serve-and-stop-consent.md | 2026-10-31T19:01:50 |  |
| K22 | Replace install-root rename with in-place managed reinstall and backup recovery | done | docs/specs/2026-11-01-in-place-managed-reinstall-with-backup.md | 2026-11-01T09:46:10 |  |
| K23 | Preserve Trae agent CLI and add OSP 0.2.0 version command | done | docs/specs/2026-11-01-agent-option-and-version-command.md | 2026-11-01T11:09:49 |  |
| K24 | Update OSP skills for dynamic version and Trae guidance | done |  | 2026-11-01T11:47:24 |  |
| K25 | Fix hook verification encoding and null stdout handling | done |  | 2026-11-01T12:48:57 |  |
| K26 | Role lifecycle - display rename, new roles, log inheritance, phase-2 id migration design | done | docs/specs/2026-11-03-role-lifecycle.md | 2026-11-03T15:45:37 |  |
| K27 | Role-id migration tool - server transaction + API, CLI rename-role with backup and ledger move, tests, docs | done | docs/specs/2026-11-03-role-id-migration.md | 2026-11-03T17:33:05 |  |
| K28 | Rename role ids analyst->b-analyst and osp-analyst->r-analyst with live reference updates | done | .osp/plan.md | 2026-12-01T10:57:14 |  |
| K29 | Consolidate OSP scope - governance layer ADR (remove dispatch, parallel plan, console board) | done | .osp/plan.md | 2026-12-01T12:02:41 |  |
| K30 | Remove OSP dispatch and console board; keep file-based gate; add session key | done | docs/specs/2026-12-01-remove-dispatch-and-console-board.md | 2026-12-01T17:47:50 |  |
| K31 | Convert skill CLI examples to osp umbrella verbs and add init/graph/eval/bootstrap delegation | done | .osp/plan.md | 2026-12-01T16:44:51 |  |
| K32 | Fix stale role-server port 6666 -> 6677 in skill docs | done | .osp/plan.md | 2026-12-01T16:53:36 |  |
| K33 | Add missing ?project to retrospective work-log API calls | done | .osp/plan.md | 2026-12-01T17:10:33 |  |
| K34 | Split module analysis into TopoCodology (graph/eval, Modules view, API, skills) | done | docs/specs/2026-12-01-module-analysis-split.md | 2026-12-01T21:00:32 |  |
| K35 | Remove the OSP console; keep roles, skills, work logs, gates, and docs pipeline | done | docs/specs/2026-12-01-remove-console.md | 2026-12-01T21:24:58 |  |
| K36 | Remove the OSP runtime and terminal CLI; move gates to hooks | done | docs/specs/2026-12-01-remove-runtime-cli.md | 2026-12-01T22:02:55 |  |
