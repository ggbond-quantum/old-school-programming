# Architecture scan — K74

## Scope

Read-only scan of the OSP repository at HEAD (`c15f70c`), covering how
installation, plugin packaging, hooks, and skill path resolution work today, as
evidence input for the K74 Feature T-large ("Plugin installation — one OSP
bundle across coding agents") architecture lane.

- In scope: repository layout, install/package/hook/init entry points, skill path
  references, host manifests, script import graph, hook/gate pipelines, `.osp/`
  config and manifest schemas, tests, SAD/ADR/TRD records about install/plugin/hooks.
- Out of scope: runtime execution on other hosts (not observable here), role/workflow
  semantics, `docs/` authoring rules, and any design recommendation. No file was
  modified except this artifact.
- Method: read-only inspection with `git rev-parse HEAD`, file reads, and content
  search. Dynamic behavior that requires a host process is marked unknown.

## Repository map

OSP describes itself as a governance layer with no server, database, console, or
terminal CLI (`README.md:3-6`). All interaction is files plus small stdlib
scripts.

| Path | Role | Evidence |
|---|---|---|
| `README.md` | Entry statement, install section, layout, test commands | `README.md:19-31`, `README.md:116-136` |
| `pyproject.toml` | Package identity `old-school-programming` version `0.3.1`, `requires-python >=3.12`, zero dependencies, pytest config | `pyproject.toml:1-6`, `pyproject.toml:13-14` |
| `skills/` | 58 skill directories (57 `osp-*`), each `SKILL.md` carrying `name` + `description` | `skills/osp-init/SKILL.md:1-4`, `tests/test_osp_package.py:102-111` |
| `scripts/` | Deterministic stdlib Python modules (install, package, hook, gate, init, board, events, watchdog, …) | `README.md:121-129`, `docs/sad/05_building_block_view.md:164-184` |
| `templates/` | Canonical document templates (ADR/PRD/SAD/TRD/Spec/Plan/context/process) | `templates/sad/index.md:1`, `templates/trd/index.md:1` |
| `roles/` | 13 role packages `role.toml` + `SKILL.md` + `SOUL.md` | `README.md:51-56`, `roles/am/role.toml:1` |
| `.osp/` | Durable + derived project state (board, worklogs, context, contract, install manifest) | `README.md:14-16`, `.osp/config.json:1-4`, `.osp/install.json:1-11` |
| `.trae/` | Host wiring: `hooks.json` plus local research/scratch documents | `.trae/hooks.json:1-51`, `.trae/documents/plugin-feasibility-research.md:1` |
| `docs/` | Durable documents: SAD, ADR, PRD, Spec, TRD, plans, research | `docs/sad/index.md:1-4`, `docs/specs/2026-12-07-plugin-installation.md:1-9` |
| `tests/` | pytest suites for scripts, hooks, install, package, state contracts | `tests/test_install.py:1-10`, `tests/test_osp_package.py:1-10` |
| `evals/` | Hook policy case fixtures and runner | `evals/run_evals.py:1`, `evals/cases/osp-001-scope-good.json:1` |
| `rules/` | Always-on standing orders that cite `.trae/hooks.json` enforcement | `rules/osp-core.md:1-4` |
| `plugin/` | Generated portable plugin tree (manifest + payload copies); gitignored | `plugin/.trae-plugin/plugin.json:1`, `.gitignore:47` |
| `projects.json` | Legacy machine-runtime registry, ignored | `projects.json:1-12`, `.gitignore:25` |
| `.venv/`, `.pytest_cache/`, `uv.lock` | Local environment/build leftovers | `.gitignore:28`, `.gitignore:36` |

Generation state observed: `plugin/` exists on disk but `git ls-files plugin`
returns nothing and `git check-ignore` attributes it to `.gitignore:47`, matching
the "generated, gitignored" claim in `docs/sad/05_building_block_view.md:216-220`.

## Module boundaries and coupling

### Script layer is a flat stdlib package with lazy sibling imports

`scripts/` is an importable package (`scripts/__init__.py:1`) whose modules import
each other lazily via `from scripts import X` with an `import X` fallback for
direct execution (`scripts/osp_events.py:42-47`).

| Importer | Imports | Evidence |
|---|---|---|
| `osp_install` | `scripts.version` only | `scripts/osp_install.py:27-31` |
| `osp_package` | `scripts.version`, lazily `scripts.osp_install` at build time | `scripts/osp_package.py:18-22`, `scripts/osp_package.py:173-176` |
| `osp_hook` | `osp_trigger` only, lazily, for SessionStart trigger count | `scripts/osp_hook.py:164-170` |
| `osp_init` | `osp_check` (pre/post), `osp_board`, `osp_capabilities` | `scripts/osp_init.py:167-175`, `scripts/osp_init.py:341-347`, `scripts/osp_init.py:360-367` |
| `osp_events` | `osp_board`, `osp_docs_index`, `osp_worklog` | `scripts/osp_events.py:42-47` |
| `osp_metrics` | `osp_attention`, `osp_board`, `osp_watchdog`, `osp_worklog` | `scripts/osp_metrics.py:24-31` |
| `osp_watchdog` | `osp_attention`, `osp_board`, `osp_docs_index` | `scripts/osp_watchdog.py:26-32` |
| `osp_brief` | `osp_board`, `osp_worklog` | `scripts/osp_brief.py:34-39` |
| `osp_merge_gate` | `osp_events` | `scripts/osp_merge_gate.py:27-31` |
| `osp_sad_check` | `osp_docs_index`, `scripts.version` | `scripts/osp_sad_check.py:22-26` |
| `osp_trigger` | `osp_board` | `scripts/osp_trigger.py:38-42` |
| `osp_check` | `osp_board` (inside kanban check) | `scripts/osp_check.py:173-177` |

The `from scripts import …` form needs the parent of `scripts/` on `sys.path`;
`osp_install` and `osp_package` insert `ROOT` explicitly (`scripts/osp_install.py:27-29`,
`scripts/osp_package.py:18-20`). This is why the script directory is not
independently relocatable: moving one script per skill would break the sibling
imports referenced above (also stated in `docs/research/2026-12-07-plugin-installation-grill.md:27-31`).

### Stdlib-only constraint

Every shipped script is standard-library Python
(`docs/sad/07_deployment_view.md:142`, `docs/sad/05_building_block_view.md:161-162`).
Docstrings repeat the constraint
(`scripts/osp_install.py:14-16`, `scripts/osp_hook.py:13`). `pyproject.toml` declares
no runtime dependencies (`pyproject.toml:6`).

### Package boundary: payload is copied, not installed as a Python distribution

`PAYLOAD_DIRS = ("skills", "roles", "templates", "rules", "scripts")`
(`scripts/osp_package.py:25`) defines the shipped tree; `pyproject.toml`,
`docs/`, `tests/`, `.osp/`, and `.trae/` are excluded. The package build copies
directories only (`scripts/osp_package.py:167-171`), then synthesizes manifests,
`hooks/trae-hooks.json`, `assets/osp.svg`, `AGENTS.md`, and `README.md`
(`scripts/osp_package.py:173-183`).

### Templates are data for skills, not script inputs

No script reads `templates/`: the only script references are the cleanup
protected-path list and the package payload list
(`scripts/osp_cleanup.py:47`, `scripts/osp_package.py:25`). Templates are consumed
by skill prose (`skills/osp-doc/SKILL.md:42-49`). This limits the surface a
path-contract change must touch on the Python side.

## Data pipelines

### 1. Host hook event → ledger/state

`scripts/osp_hook.py` reads one JSON payload from stdin
(`scripts/osp_hook.py:301-309`, `scripts/osp_hook.py:322-330`), resolves the
project root from `TRAE_PROJECT_DIR`/`CLAUDE_PROJECT_DIR`, else `cwd`
(`scripts/osp_hook.py:38-42`), and dispatches four handled events plus two no-ops
(`scripts/osp_hook.py:266-273`).

- `PostToolUse` rewrites `.osp/state.md` (six-row table) and appends one record to
  `.osp/ledger.jsonl` (`scripts/osp_hook.py:108-150`, `scripts/osp_hook.py:226-237`).
- `PreToolUse` evaluates boundary / deps / hash policy from `.osp/contract.json` and
  appends a `would_block` record (`scripts/osp_hook.py:178-223`); it denies only in
  `ARMED` (`scripts/osp_hook.py:217-222`).
- `Stop` scans `.osp/plan.md` for `- [ ]` and can return `decision: block`
  (`scripts/osp_hook.py:240-263`).
- Any exception is logged to `.osp/hook-errors.log` and the process still exits 0
  (`scripts/osp_hook.py:276-289`, `scripts/osp_hook.py:331-338`).

Unknown events and a missing contract return `{}` silently (`scripts/osp_hook.py:292-298`,
`scripts/osp_hook.py:180-181`).

### 2. Git hook → commit request → archive

`GIT_HOOKS` bodies call `scripts/osp_commit_gate.py` with `--stage`
(`scripts/osp_install.py:70-74`); the installed block is delimited by markers
(`scripts/osp_install.py:75-76`). The actual installed hook on this checkout is:

```sh
python "E:/Projects/old-school-programming/scripts/osp_commit_gate.py" --stage pre-commit
```

(`.git/hooks/pre-commit:3-5`). The gate reads `.osp/commit-request.json`
(`scripts/osp_commit_gate.py:24`, `scripts/osp_commit_gate.py:48-61`), requires
`status: approved`, non-empty evidence and message, and an exact staged-file match
(`scripts/osp_commit_gate.py:79-98`), compares the commit message to the request
(`scripts/osp_commit_gate.py:118-133`), and moves the request to
`.osp/commit-history/<utc>-<role>.json` after the commit
(`scripts/osp_commit_gate.py:136-153`). The commit-msg convention check is a stub
that returns no findings (`scripts/osp_commit_gate.py:106-115`).

### 3. Installer → host config + manifest

`install()` writes `.osp/config.json` (`version`, `osp_root`, `project_id`) and
`.osp/install.json` (`version`, `osp_root`, `hooks`, `git_hooks`)
(`scripts/osp_install.py:333-348`). Host hooks are merged into
`<target>/.trae/hooks.json` with a timestamped backup (`scripts/osp_install.py:308-319`),
Git hooks are block-merged (`scripts/osp_install.py:186-207`), and the installer then
executes the real hook from a foreign cwd and requires `[OSP]` in stdout
(`scripts/osp_install.py:235-252`, `scripts/osp_install.py:350-357`). The hook
command it writes is absolute and points at the **source** repo, not the target:
`hook_command()` returns `python "<repo>/scripts/osp_hook.py"`
(`scripts/osp_install.py:83-86`, `scripts/osp_install.py:308`), observed as
`.trae/hooks.json:9`.

### 4. Package build → local registry

`build()` removes the output directory after overlap checks
(`scripts/osp_package.py:150-166`), copies payload dirs, writes both manifests and
`hooks/trae-hooks.json` (`scripts/osp_package.py:167-183`). `install()` copies the
tree to `<root>/old-school-programming/<version>/`, prunes sibling versions, and
writes a `.success` marker (`scripts/osp_package.py:192-230`). The default root is
`~/.trae-cn/plugins/local` (`scripts/osp_package.py:233-239`).

## Schemas and config

| Artifact | Shape | Evidence |
|---|---|---|
| `.trae/hooks.json` | `version: 1`; events `SessionStart`, `PreToolUse`, `PostToolUse`, `Stop`; matcher `Write\|Edit\|Replace\|Apply\|FileEdit\|FileWrite\|Save`; `timeout: 10`; `Stop.loop_limit: 3` | `scripts/osp_install.py:35-68`, `.trae/hooks.json:1-51` |
| `.osp/config.json` | `version`, `osp_root`, `project_id` | `scripts/osp_install.py:338-342`, `.osp/config.json:1-4` |
| `.osp/install.json` | `version`, `osp_root`, `hooks[]`, `git_hooks[]` | `scripts/osp_install.py:343-348`, `.osp/install.json:1-11` |
| `.osp/contract.json` | `mode` (OBSERVING/ARMED), `files_scope`, `deps`, `hash`, `_note` | `scripts/osp_init.py:39-45`, `.osp/contract.json:1-6` |
| `.osp/state.md` | six rows: current task, last action, next step, steps, enforcement, health | `scripts/osp_init.py:47-55`, `scripts/osp_hook.py:141-148` |
| `.osp/ledger.jsonl` | one JSON object per event with `ts` | `scripts/osp_hook.py:63-71` |
| `.osp/commit-request.json` | `role`, `item`, `session`, `message`, `files`, `evidence`, `status` | `docs/sad/views/data-and-state.md:183-199`, `scripts/osp_commit_gate.py:79-98` |
| Skill front-matter | `name` + `description` only | `skills/osp-init/SKILL.md:1-4`, `tests/test_osp_package.py:102-111` |
| Plugin manifest (Trae) | `name`, `version`, `description`, `author`, `keywords`, `skills: ./skills/`, `interface{}` | `plugin/.trae-plugin/plugin.json:1-40`, `scripts/osp_package.py:124-147` |
| Plugin manifest (Claude) | same common fields, no `interface` | `plugin/.claude-plugin/plugin.json:1-19` |
| Plugin hook manifest | same shape as `.trae/hooks.json` but command `python scripts/osp_hook.py` (relative) | `plugin/hooks/trae-hooks.json:1-51` |
| Version sources | `scripts/version.py` `VERSION = "0.3.1"`; `pyproject.toml` `0.3.1`; both plugin manifests `0.3.1`; SAD `0.3.1` | `scripts/version.py:7`, `pyproject.toml:3`, `plugin/.trae-plugin/plugin.json:3`, `plugin/.claude-plugin/plugin.json:3`, `docs/sad/index.md:3-4` |

Version drift observed on this machine: `.osp/config.json:2` and
`.osp/install.json:2` still say `0.2.1` while every source above says `0.3.1`.
The installer would rewrite them on the next run (`scripts/osp_install.py:333-348`).

Ignore rules matter to this design: `.trae/` (`.gitignore:51`), `.osp/config.json`
and `.osp/install.json` (`.gitignore:60-61`), `plugin/` (`.gitignore:47`), and
`docs/research/` (`.gitignore:53`) are untracked; `.gitignore` itself is
self-ignored (`.gitignore:49`). `git check-ignore -v` confirms each of those four
paths, and `git ls-files docs/research` returns nothing.

## Entry points

| Entry point | Invocation | Evidence |
|---|---|---|
| Installer CLI | `python scripts/osp_install.py --target <dir> [--repo … --dry-run --no-hooks --no-git-hook --no-seed-roles --uninstall --json]` | `scripts/osp_install.py:398-411`, `README.md:19-31` |
| Packager CLI | `python scripts/osp_package.py [--out … --install --install-root … --version …]` | `scripts/osp_package.py:246-258`, `README.md:17` |
| Hook dispatcher | host invokes `python <path>/scripts/osp_hook.py`; JSON on stdin, JSON on stdout, always exit 0 | `scripts/osp_hook.py:322-338`, `.trae/hooks.json:9` |
| Git gate | `osp_commit_gate.py --stage pre-commit\|commit-msg\|post-commit` | `scripts/osp_commit_gate.py:156-180`, `scripts/osp_install.py:70-74` |
| Init | `python <resolved>/osp_init.py --root <project root>` | `scripts/osp_init.py:159-164`, `skills/osp-init/SKILL.md:39-40` |
| Package install target | `~/.trae-cn/plugins/local/old-school-programming/<version>/` | `scripts/osp_package.py:233-239`, `docs/sad/07_deployment_view.md:116-121` |
| Skill-level preflight (only `osp-init`) | resolve via `.osp/install.json` `osp_root` → project `scripts/` → skill `../../scripts/` | `skills/osp-init/SKILL.md:25-30` |

### How skills reference runtime paths

Counting references under `skills/` (search occurrences):

- `scripts/osp_*.py`: 56 occurrences across 15 files
  (`skills/osp-watchdog/SKILL.md:16-22`, `skills/osp-attention/SKILL.md:76-81`,
  `skills/osp-dispatch/SKILL.md:32-39`, `skills/osp-workflow/SKILL.md:62-66`,
  `skills/osp-worklog/SKILL.md:62-66`).
- `templates/<dir>/`: 33 occurrences across 16 files
  (`skills/osp-doc/SKILL.md:42-49`, `skills/osp-bug/SKILL.md:45`,
  `skills/osp-mvp/routes/mvp-greenfield.md:55`).
- `roles/<id>/`: 25 occurrences across 8 files
  (`skills/osp-workflow/SKILL.md:55`, `skills/osp-dispatch/SKILL.md:15-16`,
  `skills/osp-customize/SKILL.md:1`).
- `.osp/…`: 193 occurrences across 57 files
  (`skills/osp-attention/SKILL.md:13-18`, `skills/osp-triage/SKILL.md:83-87`).

All of these are written as project-root-relative prose such as
`python scripts/osp_init.py` (`skills/osp-propagate/SKILL.md:36`) and
`python scripts/osp_watchdog.py check --json` (`skills/osp-watchdog/SKILL.md:16`).
Only two skill files use a relative `../../` form
(`skills/osp-init/SKILL.md:28`, `skills/osp-experiment/routes/experiment-validation.md:99`).
`osp-init` is the single skill with a resolution preflight; no other skill states
how to find the script when the bundle root differs from the project root.

Important implementation gap: despite the ADR wording that "the script resolves
its payload via `.osp/install.json`'s `osp_root`" (`docs/adr/2026-12-06-osp-init-spec-v2.md:44-47`),
`osp_init.py` never reads `install.json`; it resolves only `--root` /
`TRAE_PROJECT_DIR` / `CLAUDE_PROJECT_DIR` / `cwd` (`scripts/osp_init.py:178-186`).
`osp_check.py` only validates that a declared `osp_root` exists
(`scripts/osp_check.py:236-253`). The resolution order lives in the skill text,
not in code.

## Tests

| Area | Coverage | Evidence |
|---|---|---|
| Installer harness | Hooks written, `[OSP]` verification, config written, three Git hooks installed | `tests/test_install.py:20-39` |
| Hook merge | User entries preserved, idempotent (one OSP command) | `tests/test_install.py:42-64` |
| No-Git target | Skips Git hooks, no `.git` created | `tests/test_install.py:67-74` |
| Role seeding | Copies `role.toml`/`SKILL.md`, creates empty worklog, does not copy worklog content | `tests/test_install.py:77-89` |
| Uninstall | Keeps roles/docs/board/worklogs, removes OSP hook commands | `tests/test_install.py:92-119` |
| Dry run | Writes nothing | `tests/test_install.py:122-129` |
| Package build | Both manifests, version, payload dirs, hooks equal to `HOOK_TEMPLATE`, skill count parity | `tests/test_osp_package.py:42-90` |
| Packaging hygiene | No worklogs in payload; converted skills keep name/description; `commands/` absent | `tests/test_osp_package.py:93-111` |
| Unsafe output/version | Rejects repo/ancestor/payload overlap and unsafe version strings before delete/copy | `tests/test_osp_package.py:114-167` |
| Registry install | `.success` marker fields, sibling pruning, home fallback | `tests/test_osp_package.py:169-224` |
| Hook degradation | Invalid payload logs `JSONDecodeError` and exits 0 | `tests/test_hook_errors.py:15-31` |
| Hook dispatch | SessionStart context, PreToolUse deny, relative/absolute scope, PostToolUse state+ledger, Stop block, unknown events | `tests/test_hook_errors.py:34-138` |
| State contract | `update_state` preserves Enforcement/Health and increments Steps | `tests/test_state_contract.py:6-22` |
| Init | Partial install completion preserves `config.json`/`install.json` byte-for-byte; refuses file/symlink `.osp`; partial write failure exits 0 with report | `tests/test_osp_init.py:187-249` |
| Version sources | `osp_package.VERSION` and `osp_install.read_version` agree | `tests/test_version_sources.py:23-33` |
| Hook policy evals | Scope/hash/deps/gate good-bad cases plus observing and degradation | `evals/cases/osp-001-scope-good.json:1`, `evals/run_evals.py:1` |

Gaps relevant to K74:

- No test asserts the installed hook command resolves from a **foreign** project or
  that it points at the plugin registry rather than the source checkout; only the
  installer's own temp-cwd verification exercises this at runtime
  (`scripts/osp_install.py:235-252`).
- No test covers user-scope vs project-scope semantics, plugin-native hook
  manifests for hosts other than Trae/Claude, or legacy-plugin detection — none of
  which exist in code yet (hook wiring targets only `<target>/.trae/hooks.json` at
  `scripts/osp_install.py:308-319`; manifests are written only for Trae and Claude at
  `scripts/osp_package.py:178-180`).
- No test covers the `osp-init` skill preflight path order; `test_osp_init.py`
  places `install.json` in the fixture but only asserts preservation
  (`tests/test_osp_init.py:187-206`).
- `tests/__pycache__/test_hook_deploy.cpython-314-pytest-9.1.1.pyc` exists without
  a matching `test_hook_deploy.py` source; its original assertions are unknown.

## Existing SAD views, decision log, ADRs, and change TRDs

### SAD (living, `version: 0.3.1`)

| Section | Statement | Evidence |
|---|---|---|
| 05 BB4 | Deterministic stdlib scripts, including `osp_install.py` "install hooks and runtime config" and `osp_package.py` "build the portable plugin tree and install it into the local registry" | `docs/sad/05_building_block_view.md:159-184` |
| 05 BB7 | `plugin/` is a generated, gitignored tree built from five payload dirs with two manifests; "not a truth source" | `docs/sad/05_building_block_view.md:214-220` |
| 07 install | Four install steps: project hooks/config, plugin package to `~/.trae-cn/plugins/local/...`, bootstrap, init | `docs/sad/07_deployment_view.md:111-128` |
| 07 release | Bump `version.py` + `pyproject.toml` + `uv.lock`; update SAD pairs; run `osp_sad_check.py`; rebuild/install plugin | `docs/sad/07_deployment_view.md:149-161` |
| 08 versioning | Plugin manifests are generated from the single version at build time | `docs/sad/08_crosscutting_concepts.md:141-150` |
| 09 decision log | Install surface and plugin-package ADRs listed as "historical record (in force)" | `docs/sad/09_architecture_decisions.md:56-58`, `docs/sad/09_architecture_decisions.md:102-104` |
| 03 context | Plugin host loads roles/skills/hooks and is replaceable; external interface is manifests + `.trae/hooks.json` | `docs/sad/03_context_and_scope.md:49`, `docs/sad/03_context_and_scope.md:74` |
| 10 quality | Release criterion "the plugin package builds and installs at the new version" | `docs/sad/10_quality_requirements.md:83` |
| 11 debt | D9: generated, gitignored plugin tree; rebuild from source | `docs/sad/11_risks_and_technical_debt.md:42` |
| views | Installation and `.gitignore` contract; `plugin/` ignored | `docs/sad/views/data-and-state.md:284-292` |

### ADRs touching install/plugin/hooks

| ADR | Status | Content relevant here | Evidence |
|---|---|---|---|
| 2026-10-29 plugin package | accepted | Skills-only source; one generated tree from five payload dirs; `--install` to `~/.trae-cn/plugins/local/old-school-programming/1.0.0`; `plugin/` gitignored | `docs/adr/2026-10-29-plugin-package-multi-agent.md:10-15` |
| 2026-10-30 install surface | accepted | Hook dispatch via `osp hook` runtime; project keeps only hooks/install/config; `osp install --agent`; version unified at 0.1.3 | `docs/adr/2026-10-30-install-surface-and-agent-plugin.md:22-39` |
| 2026-12-01 remove runtime CLI | historical (in force) | Runtime/CLI removed; gates move to Git hooks | `docs/sad/09_architecture_decisions.md:49` |
| 2026-12-06 osp-init v2 | accepted | Checker; unsafe `.osp` refused; payload resolution order "install.json → project scripts → plugin-relative" | `docs/adr/2026-12-06-osp-init-spec-v2.md:31-47` |
| 2026-10-28 machine runtime | superseded | Three-layer machine runtime + project install + `install.json` file list | `docs/sad/09_architecture_decisions.md:60`, `docs/trd/archive/2026-10-27-role-management-system/architecture.md:100` |

Two stale statements follow from these: ADR 2026-10-30's `osp hook` runtime no
longer exists, while the installed hook is the absolute `osp_hook.py` path
(`scripts/osp_install.py:83-86`, `.trae/hooks.json:9`); the ADR is still labelled
"in force" (`docs/sad/09_architecture_decisions.md:102`). ADR 2026-10-29 hard-codes
version `1.0.0` while the current version is `0.3.1`
(`docs/adr/2026-10-29-plugin-package-multi-agent.md:14`, `scripts/version.py:7`).

### Change TRDs

No change TRD exists for plugin installation: the open write-back item "Change-level
TRD added (standard/full) for the install and hook contracts" is unchecked
(`docs/specs/2026-12-07-plugin-installation.md:155-159`). The only install-related
TRD content is archived and describes the retired runtime installer
(`docs/trd/archive/2026-10-27-role-management-system/conventions.md:45-49`).

### K74 inputs already on disk

- Spec draft: `docs/specs/2026-12-07-plugin-installation.md:1-9` (status draft,
  size T-large), decisions at `docs/specs/2026-12-07-plugin-installation.md:66-94`.
- Grill note with decisions D1–D12: `docs/research/2026-12-07-plugin-installation-grill.md:35-50`
  (untracked, see friction below).
- Board row `K74 … doing`: `.osp/kanban.md:82`.

## Friction points

Ranked by blast radius on K74.

1. **Two installation channels with no shared path contract.** `osp_install.py`
   wires host hooks with an absolute command pointing at the *source checkout*
   (`scripts/osp_install.py:83-86`, `.trae/hooks.json:9`), while
   `osp_package.py install` copies a self-contained tree to the registry and writes
   no hooks at all (`scripts/osp_package.py:192-230`). A plugin-installed bundle
   therefore has no `.trae/hooks.json` and a wired project has no registry copy; the
   Spec's "plugin-native hooks vs installer-written hooks, no double firing" is
   unbuilt (`docs/specs/2026-12-07-plugin-installation.md:84-88`).
2. **Skill path resolution exists in prose once, for one skill.** 56 `scripts/…`
   references across 15 skill files assume the project root is the bundle root
   (`skills/osp-watchdog/SKILL.md:16`, `skills/osp-workflow/SKILL.md:62`), but only
   `skills/osp-init/SKILL.md:25-30` defines a resolution order, and no Python code
   implements it (`scripts/osp_init.py:178-186`). The ADR claims the script does
   (`docs/adr/2026-12-06-osp-init-spec-v2.md:44-47`).
3. **Version drift between artifacts.** Sources say `0.3.1` (`scripts/version.py:7`,
   `pyproject.toml:3`, `plugin/.trae-plugin/plugin.json:3`), but the on-disk
   `.osp/install.json:2` and `.osp/config.json:2` say `0.2.1`; tests hard-code
   `0.3.1` (`tests/test_osp_package.py:11`).
4. **The decision source is untracked.** `docs/research/` is gitignored
   (`.gitignore:53`) yet holds the K74 grill note that fixes D1–D12
   (`docs/research/2026-12-07-plugin-installation-grill.md:35-50`); the K74 Spec is
   also untracked (`git status` shows `docs/specs/2026-12-07-plugin-installation.md`
   as `??`).
5. **Host wiring is unversioned and process-dependent.** `.trae/` is ignored
   (`.gitignore:51`), so hook config cannot be reviewed in a diff, and the installer
   explicitly tells the user to re-open the host to reload it
   (`scripts/osp_install.py:355-357`).
6. **Two hook manifests disagree on command form.** The packaged manifest uses the
   relative `python scripts/osp_hook.py` (`plugin/hooks/trae-hooks.json:9`), which
   only resolves when the cwd is the project or bundle root, whereas the installer
   deliberately writes an absolute path "so a project's cwd cannot break it"
   (`scripts/osp_install.py:84-86`).
7. **Installer still seeds roles, contrary to the K74 decision.** `install()`
   defaults `seed_roles=True` and copies role files (`scripts/osp_install.py:287-306`,
   `scripts/osp_install.py:266-284`), while D11 says roles stay manual
   (`docs/research/2026-12-07-plugin-installation-grill.md:49`) and the Spec repeats
   it (`docs/specs/2026-12-07-plugin-installation.md:91`).
8. **README counts are stale.** It says "27 `osp-*` skills" twice
   (`README.md:11`, `README.md:120`); the tree has 57 `osp-*` directories plus
   `old-school-programming` (58 total).
9. **`read_version` has no pyproject in a packaged tree.** The payload excludes
   `pyproject.toml` (`scripts/osp_package.py:25`), so the fallback chain ends at the
   `VERSION` constant (`scripts/osp_install.py:89-105`) — correct today only because
   the constant and `pyproject.toml:3` agree.
10. **Legacy machine-runtime leftovers.** `projects.json` remains at the root
    (ignored by `.gitignore:25`, content `projects.json:1-12`), and
    `.osp/roles.db` is frozen (`README.md:75-76`, `.gitignore:29`), which can mislead
    an installer rewrite.
11. **`.gitignore` is self-ignored** (`.gitignore:49`), so changes to ignore rules
    are invisible in normal review flows.

## Coupling hotspots

- `scripts/osp_install.py` ↔ `scripts/osp_package.py`: the package build imports
  the installer's `HOOK_TEMPLATE` to synthesize `hooks/trae-hooks.json`
  (`scripts/osp_package.py:173-176`). Any hook-shape change must move through both.
- `scripts/osp_hook.py` ↔ `scripts/osp_trigger.py`: SessionStart reaches into the
  trigger module to count pending items, inside a bare `except` that swallows
  failures (`scripts/osp_hook.py:164-172`).
- `scripts/osp_hook.py` ↔ `.osp/contract.json` schema: the hook reads `mode`,
  `files_scope`, `deps`, `hash` by key (`scripts/osp_hook.py:191-210`); the same keys
  are defined by init (`scripts/osp_init.py:39-45`) and edited by `/osp-arm`
  (`.osp/contract.json:6`).
- Shared helper graph around board/worklog/docs-index: 7 modules import `osp_board`,
  3 import `osp_worklog`, 3 import `osp_docs_index`
  (`scripts/osp_events.py:43`, `scripts/osp_metrics.py:26`, `scripts/osp_watchdog.py:28`,
  `scripts/osp_brief.py:36`, `scripts/osp_merge_gate.py:29`, `scripts/osp_trigger.py:40`,
  `scripts/osp_check.py:175`).
- `scripts/osp_watchdog.py` ↔ installed Git hooks: the gate check reads
  `<git>/hooks/{pre-commit,commit-msg,post-commit}` and requires
  `osp_commit_gate` in each (`scripts/osp_watchdog.py:131-153`); it does not check
  `.trae/hooks.json`.
- `scripts/osp_capabilities.py` ↔ host registry layout: it scans
  `~/.trae-cn/plugin-config.json`, `~/.trae-cn/plugins/**/.trae-plugin/plugin.json`,
  and `installed-plugins.json` (`scripts/osp_capabilities.py:196-222`), coupling the
  capability table to Trae's registry schema.
- Tests ↔ installer constants: `tests/test_osp_package.py:75-82` asserts the packaged
  hook file equals `osp_install.HOOK_TEMPLATE`, and `tests/test_install.py:34` asserts
  every command contains `scripts/osp_hook.py`.

## Affected modules

Directly affected by a plugin/install path-contract change:

- `scripts/osp_install.py` — hook template, absolute command, merge, verification,
  config/manifest writers (`scripts/osp_install.py:35-86`, `scripts/osp_install.py:287-358`).
- `scripts/osp_package.py` — payload set, manifests, hook manifest, registry install,
  `.success` (`scripts/osp_package.py:25`, `scripts/osp_package.py:124-230`).
- `scripts/osp_hook.py` — root resolution, event dispatch, state/ledger writes
  (`scripts/osp_hook.py:38-42`, `scripts/osp_hook.py:266-298`).
- `scripts/osp_init.py` — state creation; would need to validate `osp_root` if the
  decision is adopted (`scripts/osp_init.py:178-186`, `scripts/osp_init.py:310-335`).
- `scripts/osp_check.py` — `osp_root` existence check (`scripts/osp_check.py:236-253`).
- `scripts/osp_cleanup.py` — generated/protected path lists include `plugin/` and
  `templates`, `scripts`, `.trae` (`scripts/osp_cleanup.py:23-51`).
- `scripts/osp_watchdog.py` — gate hook health (`scripts/osp_watchdog.py:131-153`).
- All 15 skill files that name `scripts/…` (representative: `skills/osp-watchdog/SKILL.md:16`,
  `skills/osp-attention/SKILL.md:76`, `skills/osp-dispatch/SKILL.md:32`,
  `skills/osp-init/SKILL.md:25`).
- Manifests: `plugin/.trae-plugin/plugin.json:1`, `plugin/.claude-plugin/plugin.json:1`,
  `plugin/hooks/trae-hooks.json:1`.
- Docs: `README.md:19-31`, `README.md:116-136`; `docs/sad/05_building_block_view.md:214-220`,
  `docs/sad/07_deployment_view.md:111-128`; `docs/sad/09_architecture_decisions.md:56-58`.
- Tests: `tests/test_install.py`, `tests/test_osp_package.py`,
  `tests/test_hook_errors.py`, `tests/test_version_sources.py`.
- Ignore contract: `.gitignore:47`, `.gitignore:51`, `.gitignore:60-61`.

## Risks and unknowns

- **Unknown — host capability matrix.** Whether each host exposes a plugin-root
  variable or loads plugin-native hooks cannot be verified from this repository; the
  Spec treats it as claims to verify per host
  (`docs/specs/2026-12-07-plugin-installation.md:143-149`). The grill note records
  only `CLAUDE_PLUGIN_ROOT` as documented
  (`docs/research/2026-12-07-plugin-installation-grill.md:18-20`).
- **Unknown — Trae project-scope behavior.** The Spec asserts Trae project scope is
  skills-only (`docs/specs/2026-12-07-plugin-installation.md:147`); no code or
  fixture in this repo verifies it.
- **Risk — portability of absolute paths.** `E:/Projects/old-school-programming`
  is baked into `.trae/hooks.json:9` and `.git/hooks/pre-commit:4`; moving the repo
  or installing from a different checkout silently disables hooks until reinstall
  (`scripts/osp_install.py:83-86`).
- **Risk — user-scope hooks without project state.** Today the hook discovers the
  project purely from env/cwd (`scripts/osp_hook.py:38-42`) and writes `.osp/` when a
  contract exists; a user-level wiring that fires in a non-OSP project would create
  `.osp/` or no-op depending on the contract check
  (`scripts/osp_hook.py:180-181`, `scripts/osp_hook.py:108-113`). The Spec's
  "inert without `.osp/config.json`" rule
  (`docs/specs/2026-12-07-plugin-installation.md:77-79`) is not implemented: the hook
  never reads `config.json`, only `contract.json` (`scripts/osp_hook.py:49-54`).
- **Unknown — `.success` registry contract.** `osp_package.install` writes a marker
  with `plugin_name/registry/version/name/installed_at`
  (`scripts/osp_package.py:220-229`); whether the host requires those exact fields is
  not evidenced in this repo.
- **Risk — version drift recurrence.** Three independent version sources plus tests
  and two gitignored manifests already disagree on this checkout
  (`.osp/install.json:2`, `scripts/version.py:7`, `tests/test_osp_package.py:11`);
  the release procedure depends on a human running the sequence
  (`docs/sad/07_deployment_view.md:149-161`).
- **Unknown — whether `osp_install.py` verification passes on a host without the
  source repo present.** Verification spawns `python "<repo>/scripts/osp_hook.py"`
  (`scripts/osp_install.py:235-252`); a registry-only install has no equivalent check.
- **Risk — duplicate skill names on legacy copies.** Detection/deletion rules are
  Spec-level only (`docs/specs/2026-12-07-plugin-installation.md:89-90`); no
  detector exists in `scripts/` — `uninstall()` only removes managed hook entries
  and the two config files (`scripts/osp_install.py:361-395`).

## Receipt

- commit: c15f70c59771b59bd34561a60c1884a518477c6f
- generated: 2026-12-07T10:33:57+08:00
- mode: full
- scope: repository layout; install/package/hook/init entry points; skill path resolution; host manifests; script import graph; hook/gate pipelines; `.osp/` schemas; tests; SAD/ADR/TRD records for install/plugin/hooks
- skipped: none (runtime host execution, cross-host install behavior, and registry `.success` semantics are unobservable/unknown, not skipped)
- method: subagent
- subagent: general-purpose/K74
- token_cost: unknown
- freshness: c15f70c59771b59bd34561a60c1884a518477c6f
- evidence_count: 289
