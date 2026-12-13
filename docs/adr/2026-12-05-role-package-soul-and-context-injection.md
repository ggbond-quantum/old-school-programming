---
id: adr-2026-12-05-role-package-soul-and-context-injection
type: adr
work_item: K64
status: superseded
supersedes: null
owner: architect
created: 2026-12-05
---

# ADR: Role package contract — SOUL.md persona and AM context injection

> **Superseded 2026-12-13 (K120):** the package is now `SOUL.md` + `SKILL.md`
> and `role.toml` is retired — see
> [ADR 2026-12-13 role package](2026-12-13-role-package-two-files.md).
> Decisions 1–3 are replaced; the injection decisions stand.

> **Amended 2026-12-05 (K65):** decision 4's document-reads manifest
> (`.osp/context/reads/<id>.json`, cap 16) is replaced by worklog-record
> selection at `.osp/context/manifests/<id>.json` — see
> [ADR 2026-12-05 worklog-first injection](2026-12-05-worklog-first-injection.md).
> The package contract (decisions 1–3) stands unchanged.

- Date: 2026-12-05
- Status: superseded by 2026-12-13-role-package-two-files

## Context

The role package mixed persona and machine config in `role.toml`, carried
dead weight (`icon` display field, an empty `activation` block), and reached
bots only by accident — `osp_brief.py` embeds the raw TOML text, so the
persona fields arrived as a side effect. `SOUL.md` existed in the SAD
contract and as one stub for the architect, but nothing loaded it. The AM had
exactly one bounded `--context` excerpt to point a worker at context, with no
persistent way to say "this role should always read these files".

## Decision

1. The role package is **`SOUL.md` + `role.toml` + `SKILL.md`**. `SOUL.md`
   owns the persona (identity, communication style, principles) plus a
   bootstrap section that directs the bot to read `role.toml` and `SKILL.md`;
   it is the first file the bot receives.
2. `role.toml` keeps machine config only: `id/name/title/role/menu`. The
   `icon` field, the `activation` block, and the persona trio are removed;
   persona moves to SOUL.md with no copies left behind.
3. `osp_brief.py` embeds the package in order **SOUL → role.toml → SKILL**
   and REFUSES an incomplete package (a missing SOUL.md is an error, not a
   degradation).
4. The AM curates persistent per-role context in
   **`.osp/context/reads/<role>.json`** (object schema, repo-relative paths,
   cap 16 entries). `osp_brief.py` validates it at build time and injects the
   paths plus a must-read instruction — never file content. Per-brief extra
   context stays CLI-shaped: `--context` is repeatable.
5. The validation point is the consumer (`osp_brief.py`) only; there is no
   manifest CLI and no repair switch. All 12 role packages are reworked
   identically.

## Alternatives considered

- **SOUL.md as a pure bootstrap stub (architect's current file, generalized)**
  — rejected: persona would stay in TOML, keeping the machine/human mix that
  motivated the change.
- **Static per-role reads declared in `role.toml`** — rejected: it contradicts
  the AM-owns-injection requirement and hard-codes context that changes per
  project.
- **Manifest management CLI with write-time validation** — rejected for now:
  a second validation site is over-weight for a ≤16-entry file; the build-time
  REFUSED rules catch every failure mode with a precise message.
- **Repair switch (`--prune-reads`) for stale entries** — rejected: manual
  repair of a small list is cheaper than a new flag; revisit if drift becomes
  frequent.

## Consequences

- Positive: persona reaches every bot deterministically and first; the
  package's three files each have one job; the AM gains a persistent,
  versioned injection channel alongside the per-brief excerpt.
- Negative / costs: the brief grows by one embedded file; a missing or broken
  SOUL.md/manifest now blocks dispatch instead of degrading silently; the 12
  role packages must be reworked in lockstep.
- Follow-ups: if manifest drift becomes frequent, add a prune command;
  if per-entry annotations are needed, the object schema has one extension
  seam already reserved.
