# ADR: OSP scope after Orca — governance, not orchestration

- Date: 2026-12-01
- Status: accepted; item 5(c) narrowed by [2026-12-01-module-analysis-split](2026-12-01-module-analysis-split.md) (module analysis extracted to TopoCodology); item 6 narrowed by [2026-12-01-remove-console](2026-12-01-remove-console.md) (console removed); the server/CLI runtime was later removed by [2026-12-01-remove-runtime-cli](2026-12-01-remove-runtime-cli.md)

## Context

Orca (`https://github.com/stablyai/orca`, v1.4.282 on this machine) is an MIT multi-agent IDE: a coordinator splits work, starts workers in isolated worktrees, runs any CLI agent, exposes remote and mobile control, and stores bot identity in `SOUL.md` / `MEMORY.md`. It owns the execution layer.

OSP still ships its own execution layer. [skills/osp-workflow/SKILL.md](../../skills/osp-workflow/SKILL.md) steps 6–10 open a `run-start`, launch one sub-agent per role sequentially, and close the run; the server stores `workflow_runs.roles`; the console exposes a Board tab (F13 in the [role-system PRD features](../prd/archive/2026-10-27-role-management-system/features.md)). These duplicate Orca's stronger orchestration and a generic task UI, and they pull maintenance away from the parts Orca does not provide.

The [2026-10-29 scope ADR](2026-10-29-osp-scope-after-trae-review.md) narrowed OSP against Trae but deliberately kept role dispatch and the console. Orca changes that calculus: execution is commoditized, while project-level accountability, gates, and architecture evaluation are not.

The author decided on 2026-12-01 to remove multi-agent scheduling, parallel features, and the console Board; to keep role personas and responsibilities only for initializing Orca bots; and to focus on work logs and documents, process gates and beginner explanations, and module/architecture evaluation.

## Decision

1. **OSP is a governance layer, not an orchestrator.** Orca executes; OSP defines roles, records work, gates commits and evidence, explains blocks, and evaluates architecture.
2. **Remove OSP-owned scheduling and parallel execution.** Retire the M3 dispatcher: the sub-agent dispatch steps in `osp-workflow`, the dispatch semantics of `run-start`/`run-close`, `workflow_runs.roles`, and all parallel plans. Keep a minimal work-session key only for grouping work logs; it never launches an agent. No parallel code exists yet, so this cancels the plan rather than deleting shipped behavior.
3. **Remove the console kanban, keep the file-based gate.** Delete the console Board tab and the server board API. Keep `.osp/kanban.md`, `scripts/osp_board.py`, the Spec-bound done-gate, and the CLI board verbs: the done-gate is a process gate, the UI is the redundant part.
4. **Role packages become Orca bot blueprints.** `roles/<id>/role.toml` + `SKILL.md` stay canonical persona/responsibility definitions. They are consumed when initializing an Orca bot (export to `SOUL.md` / prompt) and remain the `role_id` anchor for work logs. Menu-driven dispatch is deprecated; menus may stay as documentation. OSP never launches sub-agents.
5. **Focus investment.** (a) Work logs and documents: durable `role_id`-attributed logs linked to Spec/ADR, files, commit hash, and evidence; the document pipeline stays. (b) Process gates and beginner explanations: commit gate, evidence gate, OBSERVING/ARMED, reason codes, `osp-why`; every block states why and how to resolve it. (c) Module graph and architecture evaluation: keep `osp-graph` / `osp-eval` and the console Modules view; add a falsifiable role×module fit report later. (Later moved to the standalone TopoCodology project by the [split ADR](2026-12-01-module-analysis-split.md).)
6. **Console scope.** Keep Roles, Work logs (list + constellation), and Modules. Remove Board. (The console was later removed entirely by the [console-removal ADR](2026-12-01-remove-console.md).)
7. **Orca integration is a consumer, not a controller.** A separate adapter exports role blueprints and ingests Orca execution evidence into the ledger. It does not make OSP an orchestrator.

## Alternatives considered

- **Compete with Orca on orchestration** — rejected: Orca is stronger on parallel worktrees, remote/mobile, and any-CLI-agent execution, and ships daily; OSP would be a worse copy.
- **Delete the role system** — rejected: persona/responsibility definitions and `role_id` attribution are still needed for Orca bot initialization and audit, and they are the join key for a future falsifiable organizational-design test (role boundary vs module boundary).
- **Remove the file-based kanban too** — rejected: the Spec-bound done-gate is a process gate; only the console Board is redundant. The file and CLI cost little.
- **Build an Orca plugin panel first** — deferred: UI is not the bottleneck; the ledger and gates are.
- **Keep the status quo** — rejected: maintenance cost and diffuse focus.

## Consequences

- Positive: a smaller surface and a clear boundary; no duplicated orchestration; all investment goes to the unique governance value; work-log data accumulates for the falsifiable role×module fit.
- Negative / costs: M3 code and tests are removed; `workflow_runs` and `/api/runs` need a schema/API transition; users who relied on OSP dispatch must use Orca or manual role loading; the console loses a view; role menus become documentation.
- Follow-ups: write an implementation Spec with the removal inventory and deprecation sequence; update `README.md`, `docs/README.md`, and PRD features F11/F13; add `osp role export --format orca` and an Orca evidence ingestion path; add the role×module fit report on top of `osp_eval`; keep the commit gate, evidence gate, work logs, roles, modules, and hooks intact during the transition.
