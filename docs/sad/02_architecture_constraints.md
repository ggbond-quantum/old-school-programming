---
type: sad
version: 0.6.0
applies_to: 0.6.0
---

# 02 Architecture Constraints

> Up: [index.md](index.md) · Previous: [01 Introduction and goals](01_introduction_and_goals.md) · Next: [03 Context and scope](03_context_and_scope.md)

Constraints are not preferences. A change that violates one of these needs an
accepted ADR first, then a SAD update.

## Structural constraints

| # | Constraint | Consequence | Source |
|---|---|---|---|
| C1 | **Files are the truth.** `docs/**`, `roles/**`, `.osp/roles/*/worklog.jsonl`, and `.osp/kanban.md` outrank every derived or external view. | Derived caches may be rebuilt; Orca state is reference only. | [ADR 2026-12-02 AM](../adr/2026-12-02-am-account-manager.md), [05 Building block view](05_building_block_view.md) |
| C2 | **No runtime server, database index, web console, or terminal CLI.** The retired runtime is not reintroduced. | All interaction is through files, the plugin host UI, and small stdlib scripts. | [ADR 2026-12-01 remove runtime CLI](../adr/2026-12-01-remove-runtime-cli.md), [ADR 2026-12-01 remove console](../adr/2026-12-01-remove-console.md) |
| C3 | **Local-first and single-account.** One human account; no RBAC, permissions, or multi-user team model. | Attention is counted per human; no server-side identity. | [ADR 2026-12-01 OSP scope after Orca](../adr/2026-12-01-osp-scope-after-orca.md) |
| C4 | **Git is the transport for code and durable docs.** Commit and merge gates are Git hooks plus local branch rules. | No PR-hosted merge path; no auto-merge; hooks fail closed. | [06 Runtime view](06_runtime_view.md) |
| C5 | **Orca is the only execution transport.** When Orca is unavailable, the agent reports the blocker and stops; there is no sequential fallback. | The work item stays blocked until Orca returns; files and attention do not change. | [ADR 2026-12-16 Orca-only transport](../adr/2026-12-16-orca-only-transport.md), [07 Deployment view](07_deployment_view.md) |
| C6 | **No background daemon.** The watchdog is a route-lead duty triggered by dispatch, checkpoint, session start, or an optional automation tick. | Health is recorded in `.osp/state.md`; no always-on service. | [06 Runtime view](06_runtime_view.md) |
| C7 | **The global attention ledger is machine-local.** `~/.osp/attention.jsonl` is scheduling metadata only. | No cross-machine sync; two machines can double-book slots until a redesign. | [11 Risks and technical debt](11_risks_and_technical_debt.md) |

## Technology constraints

| # | Constraint | Consequence |
|---|---|---|
| T1 | Python **3.12+**, standard library only for shipped scripts; `pytest` is the only development dependency. | Scripts run in a frozen installer without third-party packages. |
| T2 | Documents are **Markdown + YAML front-matter + Mermaid**. No AsciiDoc anchors, binary source, or generated PDF/DOCX as truth. | Git can diff and review every document; exports are derivatives. |
| T3 | The SAD front-matter is `type: sad`, `version`, `applies_to` only. Other document types keep their existing front-matter. | The docs index can infer the SAD status and ID; the SAD check can enforce one version. |
| T4 | Naming is lowercase ASCII slugs with ISO dates: `docs/<type>/<yyyy-mm-dd>-<title>.md` (single-file types). | Sorting and cross-links are predictable. |
| T5 | Windows is the primary host (PowerShell 5 compatibility), with macOS/Linux expected to work. | Avoid POSIX-only shell assumptions in scripts and hooks. |
| T6 | The plugin host (Trae / Claude) supplies the UI and model access; OSP supplies roles, skills, hooks, and file contracts. | No custom front end; the host may change without changing truth. |

## Documentation constraints

| # | Constraint | Consequence |
|---|---|---|
| D1 | Every durable document has YAML front-matter; legacy documents are marked `legacy`, never rewritten. | The docs index is rebuildable. |
| D2 | The SAD is a living document, not a dated snapshot. Git history is its change log. | No per-release SAD copies. |
| D3 | The SAD is a synthesis, not a decision source. Decisions live in ADRs and the decision log. | A SAD text edit alone cannot override a decision. |
| D4 | TRDs are **per-change technical requirements**, not project-level design documents. | No duplicate project-level architecture authority. |
| D5 | The SAD is not a `primary_doc` and does not participate in the done gate. | Work items close on their Spec; a manual ADR or Algorithm Note stands alone. |

## Security and privacy constraints

- The repository and `.osp/` may contain project content; secrets must not be
  written into documents, tickets, worklogs, or the global attention ledger.
- The global attention ledger stores only scheduling metadata (`slot_id`,
  `project_id`, `item`, `ticket`, timestamps, reason), never project content.
- Scripts do not contact a server by default. Network access is limited to
  explicit tooling such as package installation or the optional Orca CLI.
- The commit gate fails closed: a missing or invalid request blocks the commit.
