---
id: adr-2026-12-13-role-package-two-files
type: adr
work_item: K120
status: accepted
supersedes: adr-2026-12-05-role-package-soul-and-context-injection
owner: am
created: 2026-12-13
---

# ADR: The role package is SOUL.md plus SKILL.md; skills live in SOUL

- Date: 2026-12-13
- Status: accepted

## Context

The three-file role package keeps machine config in `role.toml`: `id`, `name`,
`title`, a one-line mission, and a `[[menu]]` list. The mission duplicates the
SKILL.md Overview; the menu duplicates the skills a role may load, and the
prompt-only entries (`ADR`, `STEP`, `WB`, ...) carry behavior that exists
nowhere else. The file also forces a TOML parser into the brief builder and a
third file into every install and seed path. Role-to-skill ownership has
drifted too: the AM holds the four delivery workflows, the reviewer holds no
review skill at all, and the engineer's receive-review menu outlived that
skill's move to the PM.

## Decision

1. The role package is **`SOUL.md` + `SKILL.md`**. `role.toml` is retired.
2. `SOUL.md` carries the persona (Identity, Principles) and a `## Skills`
   table: skill, when to use it, and the menu code for the six user-facing
   entries. The table lists responsibilities, not a tool whitelist.
3. `SKILL.md` carries the mission (Overview), read/produce contracts,
   preflight, activation, and boundaries; no machine config.
4. `osp_brief.py` loads SOUL plus SKILL and refuses a package missing either
   file; the brief embeds SOUL, then SKILL. `osp_install.py` seeds both files;
   the builder emits the two-file package.
5. Skill ownership: AM `triage`, `attention`, `watchdog`, `board`, `pr`,
   `integrated-acceptance`; PM `problem-definition`, `prd`, `spec`, `feature`,
   `bug`, `experiment`, `mvp`, `receive-review`, `correct-course`,
   `attention`, `decompose`; architect `architecture`, `architecture-design`,
   `codebase-design`, `adr`, `trd`, `sad`, `refactor`, `propagate`, and the
   `baseline` mode; algo-designer `algorithm` (and `experiment` read-only);
   engineer `build`, `experiment`, `baseline`, `wizard`, `serena`; reviewer
   `code-review`, `doc-review`; ui-designer `prd`, `codebase-design`, `spec`;
   builder no OSP skill.

## Plain-language summary (mandatory, <= 150 words)

We are removing one of the three files that describe a team role. The old
`role.toml` repeated what the other two files already said, and it forced every
tool to parse a special format just to learn a role's name and menu. After this
change a role is two readable Markdown files: SOUL.md says who the role is and
which skills it may use; SKILL.md says how it works. Nothing a bot can do is
lost — the skill list moves next to the persona, and the ownership mistakes
(the reviewer had no review skill, the AM ran delivery workflows) are fixed at
the same time. The cost is a one-time rewrite of eight role folders plus their
tests.

## Alternatives considered

- **Keep `role.toml` and only fix the menus** — rejected: the duplication, the
  parser, and the third install file remain.
- **Put the skill table in `SKILL.md`** — rejected: SKILL.md is the procedure;
  the persona file is what every bot reads first and what decides "who may do
  what".
- **Generate `role.toml` from `SOUL.md`** — rejected: a derived machine file
  adds a build step and a second source of truth.

## Consequences

- Positive: one readable source per concern; no TOML parser in the brief path;
  role ownership matches the routes and the phase surface.
- Negative: the six menu codes live in a Markdown table, so a typo is caught by
  tests, not by a parser.
- Follow-ups: every former prompt-only behavior points at its skill (ADR,
  receive-review, write-back check); the SAD role-package views and the docs
  glossary are updated in the same work item.
