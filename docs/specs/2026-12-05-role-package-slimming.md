---
id: spec-2026-12-05-role-package-slimming
type: spec
work_item: K64
status: accepted
supersedes: null
owner: architect
created: 2026-12-05
---

# Spec: Role Package Slimming and Context Injection

> **Amended 2026-12-05 (K65):** decisions D4–D7 below describe the
> `.osp/context/reads/<id>.json` document-reads manifest (cap 16). That
> mechanism is replaced by worklog-record selection at
> `.osp/context/manifests/<id>.json` — see
> [Spec 2026-12-05 worklog-first injection](2026-12-05-worklog-first-injection.md).
> The package contract (D1–D3) stands unchanged.

- Date: 2026-12-05
- Status: accepted
- Traces to: [ADR 2026-12-05 role package soul and context injection](../adr/2026-12-05-role-package-soul-and-context-injection.md);
  [SAD 05 building block view](../sad/05_building_block_view.md);
  [SAD data-and-state view](../sad/views/data-and-state.md)
- Tech refs: [scripts/osp_brief.py](../../scripts/osp_brief.py);
  [tests/test_osp_brief.py](../../tests/test_osp_brief.py);
  [skills/osp-dispatch/SKILL.md](../../skills/osp-dispatch/SKILL.md);
  [skills/osp-workflow/SKILL.md](../../skills/osp-workflow/SKILL.md)

## Background

The role package (`roles/<id>/`) carries persona and machine config in one
file (`role.toml`). Display-only fields (`icon`) and empty blocks
(`activation`) ride along, and the persona fields
(`identity`, `communication_style`, `principles`) are only reachable by bots
because `osp_brief.py` embeds the raw TOML. `SOUL.md` exists as a concept in
the SAD and as one stub file (`roles/architect/SOUL.md`), but nothing wires
it. The AM has no way to say which files a role should read beyond one
bounded `--context` excerpt per brief.

## Goals and non-goals

**Goals**

- A three-file role package with clear ownership: `SOUL.md` (persona +
  bootstrap), `role.toml` (machine config), `SKILL.md` (operating procedure).
- `osp_brief.py` composes the brief as SOUL → role.toml → SKILL, refuses an
  incomplete package, and injects an AM-curated reads list.
- The AM can curate per-role persistent context via
  `.osp/context/reads/<role>.json` and per-brief context via repeatable
  `--context`.

**Non-goals**

- No manifest management CLI; the AM hand-edits the JSON and `osp_brief.py`
  validates at the consumer.
- No repair switch for stale read entries; refusal plus manual edit is enough
  for a ≤16-entry list.
- No active/legacy split of roles; all 12 role packages get the same
  treatment.
- No change to the commit, merge, evidence, or done gates.

## Decisions

| # | Decision |
|---|---|
| D1 | The role package is `SOUL.md` + `role.toml` + `SKILL.md`. `SOUL.md` carries persona (`Identity`, `Communication style`, `Principles`) plus a `Basics` bootstrap section that directs the bot to read `role.toml` and `SKILL.md`. Report contract stays in the brief, not in SOUL. |
| D2 | `role.toml` slims to `id/name/title/role/menu`. Deleted: `icon`, the `activation` block, and the persona trio (moved to SOUL.md, no copies left). `name`/`title` stay (worklog display). Role ids stay immutable. |
| D3 | `osp_brief.py` embeds the package in order SOUL.md → role.toml → SKILL.md and updates the Context "Role package" line to name all three files. A package missing `SOUL.md` is REFUSED, same as a missing `role.toml` or `SKILL.md`. |
| D4 | The reads manifest lives at `.osp/context/reads/<role>.json` and is committed. Object schema: `{"role": "<id>", "reads": ["<repo-relative path>", ...]}`. A `role` field that mismatches the file name is REFUSED. |
| D5 | Manifest validation at brief build time: each entry must be a repo-relative path (no absolute, no `..`), the file must exist, duplicates are de-duplicated, and the list is capped at **16** entries — over the cap is REFUSED, never silently truncated. A missing or empty manifest means today's behavior. |
| D6 | The brief injects the reads list as **paths plus a must-read instruction**, never file content, so the 24 000-character brief budget survives. |
| D7 | `--context` becomes repeatable (`action="append"`); every excerpt still must live under `.osp/context/` with the 4 000-character per-excerpt limit, rendered as multiple "Context excerpt" sections. |
| D8 | All 12 role packages are reworked identically (am, engineer, architect, reviewer, ux-designer, algo-designer, dev, builder, pm, b-analyst, r-analyst, osp-architect); SKILL.md sections referencing the removed `activation` block are cleaned in the same pass. |
| D9 | Wiring: `skills/osp-dispatch/SKILL.md` notes the automatic reads injection and that the AM may update the manifest before dispatch; `skills/osp-workflow/SKILL.md` changes the local activation order to SOUL.md → role.toml → SKILL.md; SAD views 05 and data-and-state are synced in the same change. |

## Acceptance criteria

- [x] AC1 `roles/*/role.toml` contain only `id`, `name`, `title`, `role`, and `menu` (plus the `[role]` table); no `icon`, `activation`, `identity`, `communication_style`, or `principles` anywhere in `roles/`. (tomllib validation 2026-12-05; residual grep clean; `status` retained on inactive roles)
- [x] AC2 Every `roles/*/SOUL.md` has the four sections Basics, Identity, Communication style, Principles, and its Basics section directs the bot to read `role.toml` and `SKILL.md`.
- [x] AC3 `tests/test_osp_brief.py` covers: SOUL-first ordering, REFUSED on missing SOUL.md, manifest injection as paths, REFUSED on role mismatch / absolute path / `..` / missing file / over-cap, de-duplication, missing-or-empty manifest = unchanged behavior, and repeatable `--context`; the suite passes. (20 brief tests green; full suite 207 passed)
- [x] AC4 `skills/osp-dispatch/SKILL.md` and `skills/osp-workflow/SKILL.md` document the new package order and the manifest; SAD views 05 and data-and-state match the shipped contract.
- [x] AC5 `python scripts/osp_brief.py --help` shows the repeatable `--context` flag; a manual dry run on an active role produces a brief containing the SOUL section header. (dry run: K51 / engineer, 7129 chars, "## Role soul (SOUL.md)" present)
