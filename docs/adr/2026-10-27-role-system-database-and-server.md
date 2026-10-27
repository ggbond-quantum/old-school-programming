# ADR: Role files stay canonical; a local server indexes them and records work

- Date: 2026-10-27
- Status: accepted

## Context

ADR [2026-10-22-role-cards-canonical](2026-10-22-role-cards-canonical.md) decided that OSP roles are small file cards, deliberately not database rows, so a beginner can read and review every role in git. That held for four thin cards and a single-agent workflow.

The new requirement adds six BMAD personas, per-role work logs, a commit-approval gate, and a module graph. These need queries, joins, and an append-only operational record. Storing profiles only as files cannot answer "which roles touched `server/commits.py`" or "show the last five logs for this role" without re-parsing the tree. Storing everything only in a database would bury role definitions in a binary file and weaken review.

Evidence for the reference UX: Hindsight's Constellation view (dark canvas, force layout, brightness by connectivity, edge colors by relation type, stable positions, zoom/pan/hover) is the visual target supplied by the user. The user's Obsidian notes fix the profile fields, the `customize.toml` + `SKILL.md` package shape, and the work-log keys.

## Decision

Keep `roles/<id>/role.toml` + `SKILL.md` as the committed authoring source, and treat `.osp/roles.db` (SQLite) as a rebuildable index plus the runtime record for work logs, commit requests, runs, and module snapshots. Expose it through a localhost FastAPI server on port 6666, a TypeScript console, and a Node `roleloader` CLI; the workflow dispatches one sub-agent per selected role and gates every commit through a main-agent approval.

## Alternatives considered

- **Database canonical, files exported** — rejected: binary in git, opaque diffs, and role review becomes a UI task instead of a file review.
- **Files only, parse on demand** — rejected: cannot support joins, log history, commit decisions, or graph payloads without a cache that we would rebuild badly by hand.
- **Depend on Hindsight or another memory server** — rejected: it solves semantic memory/consolidation, which is out of scope; it also adds a heavy runtime for a work-log inspector.
- **Electron/Tauri desktop shell** — rejected: a localhost web console is enough and keeps the stack small.
- **Let sub-agents commit directly** — rejected: no review point, and concurrent roles can rewrite each other's history; the user explicitly asked for a commit request gate.

## Consequences

- Positive: role definitions remain reviewable in git; logs and commit decisions become queryable; the console can render profiles, constellation, and modules from one API; the DB can be deleted and rebuilt with `roleloader sync`.
- Negative / costs: two sources to keep consistent (files ↔ DB); a local process to start/stop; a new Python/Node/TypeScript toolchain; commit approval adds a deliberate pause.
- Follow-ups: M2 console (constellation + module graph), M3 workflow dispatch, and later Docker packaging. Supersedes ADR 2026-10-22-role-cards-canonical.
