---
type: sad
version: 0.4.2
applies_to: 0.4.2
---

# 08 Crosscutting Concepts

> Up: [index.md](index.md) · Previous: [07 Deployment view](07_deployment_view.md) · Next: [09 Architecture decisions](09_architecture_decisions.md)

These rules apply across documents, roles, and scripts. When a local rule
conflicts with one of these concepts, the concept wins unless an ADR changes it.

## 8.1 Front-matter contract

Every durable document starts with a YAML block. It is the input to the docs
index, the watchdog, and the SAD check.

| Type | Required keys | Notes |
|---|---|---|
| ADR / Spec | `id`, `type`, `work_item`, `status`, `supersedes`, `owner`, `created` | Bug Spec adds `severity`, `size`, `size_history`; Experiment Spec adds `mode`, `frozen_at`, `protocol_source`. |
| PRD overview | `id`, `type: prd`, `version`, `applies_to` | Living; no `status` field; one revision-history row per update. |
| PRD phase / Change TRD | `id`, `type`, `work_item`, `status`, `owner`, `created` | A phase freezes when the next opens; a TRD exists only when the technical route changes. |
| Change TRD | `id`, `type: trd`, `work_item`, `status`, `supersedes`, `owner`, `created` | One file per change. |
| Algorithm Note | `id`, `type: algorithm`, `work_item`, `status`, `supersedes`, `owner`, `created` | Protocol and verdict. |
| SAD | `type: sad`, `version`, `applies_to` | Living document; no `id`, `status`, `owner`, `work_item`, or `supersedes`. |

Legacy documents without front-matter are not rewritten; the index marks them
`status: legacy`. New documents must have front-matter.

## 8.2 Docs index

`.osp/docs/index.jsonl` is a derived cache of every Markdown file under the
document directories (`prd`, `trd`, `specs`, `adr`, `algorithms`, `plans`,
`sad`). It is rebuilt deterministically from front-matter:

```json
{"ts":"...","event":"created","doc":"docs/specs/x.md","doc_id":"spec-2026-12-02-x","work_item":"K37","type":"spec","status":"draft","supersedes":null,"owner":"pm","created":"2026-12-02","rev":"sha256:..."}
```

For `docs/sad/**` the entry is inferred and includes the type/version fields:

- `doc_id`: `sad:<repository-relative-path>`
- `type`: `sad` (read from the YAML)
- `status`: `living`
- `work_item`: `null`
- `version` / `applies_to`: copied from the YAML

When the index disagrees with a document, the document wins and the index is
rebuilt. `python scripts/osp_docs_index.py rebuild` writes it;
`check` fails on drift. The index is gitignored.

## 8.3 Truth hierarchy

| Layer | File | Answers | On conflict |
|---|---|---|---|
| 1 | `docs/**` | What was decided, what the spec is | Highest |
| 2 | `.osp/roles/*/worklog.jsonl` | Who did what, evidence, where the session is | Next |
| 3 | `.osp/kanban.md` | Where the work item stands now | Align with layers 1–2 |
| 4 | Inbox / docs index / state / attention ledger / Orca | Queues and derived views | Lowest; rebuildable ones follow the rules |

When the same fact conflicts, the higher layer wins. The detailed file
contracts and rebuild rules are in
[views/data-and-state.md](views/data-and-state.md).

## 8.4 Write ownership and concurrency

**One writer per file.**

| File | Writer | Lock |
|---|---|---|
| `docs/**` | The responsible specialist | Normal Git flow |
| `experiments/**` | Engineer | Normal Git flow |
| `.osp/experiments/**` | Engineer | Ignored raw data |
| `.osp/roles/*/worklog.jsonl` | The role itself | Per-role lock file |
| `.osp/kanban.md` | route lead | Route-lead lock |
| `.osp/inbox.jsonl` | route lead | Route-lead lock |
| `.osp/docs/index.jsonl` | route lead | Route-lead lock |
| `.osp/state.md` / `.osp/plan.md` | route lead | Route-lead lock |
| `~/.osp/attention.jsonl` | All route leads | Global lock |
| `.osp/commit-request.json` | Worker lead / decision lead | Commit gate |

Two tasks that touch the same file must serialize; a delivery item uses one
worktree and the worker lead serializes its stages. The route lead owns
`.osp/` state, specialists own `docs/`, and each role owns its own worklog.

## 8.5 Naming and dates

- Dates are ISO `yyyy-mm-dd`; timestamps in state files are ISO 8601 with a
  timezone.
- Titles are lowercase ASCII slugs with hyphens.
- Single-file documents: `docs/<type>/<yyyy-mm-dd>-<title>.md`.
- The SAD uses fixed numeric section names (`01_…` through `12_…`) and a
  `views/` subdirectory.
- Commit messages are Conventional Commits in English; the commit gate reserves
  the message check for a later rule.
- Code naming (variables, classes, functions, files, data fields) follows
  [views/code-conventions.md](views/code-conventions.md) — advisory only.

## 8.6 Evidence and TDD

- RED evidence precedes implementation for Feature, Bug, and Experiment
  instruments. A Refactor uses a behavior baseline instead; a new-behavior test
  means the work is a Feature, not a refactor.
- The commit request carries non-empty `evidence`; the reviewer checks it.
- The done gate is type-aware: a Spec's unchecked `- [ ]` criteria block a done
  move; architecture and algorithm rows require an accepted primary document.
- The route lead may sign the evidence gate only for a reversible Feature
  change where review was skipped; one-way doors and T-large never skip review.

## 8.7 Reversibility and silence

Every ticket carries `reversibility` and `default_action`.

- Two-way consultation executes the recommendation at the deadline and records
  the assumption.
- One-way mandatory, acceptance, and merge block indefinitely; silence is never
  consent.
- A reversible execution choice the agent is fully confident about is recorded
  directly in the worklog, not filed as a ticket.

## 8.8 Gates and circuit breakers

The gate groups are definition, execution, and completion
([06 Runtime view](06_runtime_view.md)). The circuit breaker states are:

```text
normal → degraded (stop new dispatch, finish in-flight) → frozen (P0 and human work only)
```

Triggers include 2 gate bypasses in 7 days, 3 stalls on the same task, 2
acceptance rejections on the same item, a queue over 6, a one-way ticket blocked
over 48 hours, or a gate offline for more than one checkpoint. Leaving `frozen`
requires a human ticket.

## 8.9 Watchdog and health

The watchdog is a route-lead duty, not a daemon. It checks gate health, mainline,
gate bypass, worker health, work-item health, attention health, and state health.
Deterministic repairs are recorded; non-deterministic repairs open a ticket.
The `Health` row in `.osp/state.md` is the only report.

## 8.10 Versioning and release

- `scripts/version.py` is the single shipped version constant; `pyproject.toml`
  and `uv.lock` carry the same version.
- The doc layer uses date-stamped filenames, not versions; the SAD is the
  exception and carries `version`/`applies_to`.
- At release, every SAD file moves to the new version pair; the SAD check
  verifies one pair and a match with `scripts/version.py`.
- The plugin manifests are generated from the same version at package build
  time.

## 8.11 Teaching and decision support

Architecture and Algorithm decisions require a plain-language brief in the
primary document **before** the decision ticket opens. The brief explains the
problem, options, consequences, and recommendation; the ticket references it
and does not duplicate it. The short version may be re-pitched on request; the
detail stays in the document
([ADR 2026-12-03 decision support](../adr/2026-12-03-decision-support-and-teaching-layer.md)).

## 8.12 Legacy and migration

- Legacy documents are marked `legacy`, never rewritten.
- Worklog records are append-only history in schema v2: `date` is a
  minute-stamp (`YYYY-MM-DDTHH:MM`, local, no timezone), and the field set is
  `date`, `role_id`, `item`, `summary`, `files`, `commit`, `evidence`,
  `session`, `spec`, `orca_session_id`, `worktree_id`, `decision`. The
  machine fields `role_id`, `orca_session_id`, and `worktree_id` are
  auto-filled by the writer; humans never hand-fill them. The full schema,
  write discipline, and consumers live in `skills/osp-workflow/osp-worklog.md`.
- Readers tolerate every record generation through one dual-read helper
  (`scripts/osp_worklog.py`): legacy `commit_hash` resolves to `commit`,
  `session_ref` to `orca_session_id`, and date-only vs minute-stamp `date`
  both count for a day. Legacy records (including the `run_id` era) are never
  rewritten, backfilled, or migrated; a missing field reads as empty.
- `.osp/roles.db` was removed in K81 (client decision); nothing reads it.
- The project-level TRD 01–07 are archived, not deleted; links point to the SAD
  or to the archive redirect.
- The SAD is a living document with Git history; there are no per-release SAD
  snapshots.

## 8.13 Security and privacy

- The repository is the trust boundary; no server-side identity or permissions.
- Secrets never enter documents, tickets, worklogs, or the global attention
  ledger.
- The global ledger stores scheduling metadata only.
- Scripts do not contact the network by default.
- The commit gate fails closed; the merge gate never auto-merges.

## 8.14 Determinism and testability

- Shipped scripts use only the Python standard library.
- The docs index output is deterministic and sorted by `doc`.
- The SAD check is deterministic: same files, same version, same result.
- Tests live in `tests/` and cover gates, board, attention, docs index, watchdog,
  templates, packaging, and version sources.
- No hidden background process changes state; every write is attributable to a
  role or a script.

## 8.15 Extension interface

- `.osp/extensions.json` (schema version 1) is the declarative registry for
  future software-engineering disciplines. Entries declare `id`, `title`,
  `stages`, and `enforcement`, plus optional `checks`, `documents`, `skill`, and
  `notes`. There is no executable hook and no eighth work type.
- Stages are `framing`, `specify`, `architecture`, `execute`, `review`,
  `accept`, and `close`. At a matching stage the enabled checks join the
  checklist, the document requirements apply to the named artifacts, and the
  optional skill is loaded as a reference.
- Activation is the `- Extensions: <id>, ...` line in `.osp/plan.md` (`none` by
  default). `advisory` entries add items only; `required` entries block once
  enabled. Registration alone never enforces anything.
- `scripts/osp_extension.py check` validates the schema and the enabled ids; an
  invalid enabled registry is `BLOCKED: invalid extensions`. `list` reports
  `enabled` or `available`. The validator never executes code or edits files.
- The contract is owned by `skills/osp-workflow/osp-extension.md`; templates live in
  `templates/extension/`.
