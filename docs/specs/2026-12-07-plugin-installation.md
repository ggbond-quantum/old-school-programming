---
id: spec-2026-12-07-plugin-installation
type: spec
work_item: K74
status: active
supersedes: null
owner: architect
created: 2026-12-07
size_history: T-large @ intake (release/install contract, >10 files, crosses installer/hook/packaging boundaries)
---

# Spec: Plugin installation — one OSP bundle across coding agents

- Date: 2026-12-07
- Status: active (implementation complete; awaiting merge acceptance)
- traces_to: PRD [Features — F1](../prd/features.md)
- Tech refs: SAD 05 Building block view (BB7 generated plugin package, Distribution); SAD 06 Runtime view (commit gate and hooks); SAD 07 Deployment view; SAD 09 Architecture decisions; `scripts/osp_install.py`, `scripts/osp_hook.py`, `scripts/osp_package.py`, `README.md`

## Background

OSP currently reaches users through a generated Trae/Claude plugin tree
(`osp_package.py`) plus a project wiring script (`osp_install.py`) that writes
Trae hooks and Git hooks. That install surface covers only two hosts, it is
installed by our own registry copy, and skills resolve runtime paths as if the
project root were the OSP repository. The client wants OSP treated as one
plugin bundle that any coding agent can install directly from this repository,
at user or project scope, without an official marketplace listing.

A `grilling` session on 2026-12-07 settled the model: one repository is one
versioned bundle; each host installs that bundle with its own native command;
the bundle is not split into per-skill packages; `scripts/` and `templates/`
are not migrated. The remaining design is the path contract that lets a skill
find the bundle root, and the per-host hook/scope matrix.

## Goals and non-goals

**Goals**

- Keep the repository root as the single OSP bundle: `skills/`, `scripts/`,
  `templates/`, `scripts/version.py`, `pyproject.toml`, and host manifests share
  one version.
- Provide a documented, direct-from-repository install command per host; no
  official marketplace submission is required for any command.
- Support user scope and project scope. Project state (`.osp/`) and Git hooks
  are always project-level; a user-scope plugin becomes inert in projects
  without `.osp/config.json`.
- Define one portable path contract: the SessionStart injection defines
  **OSP_ROOT** (the bundle root), and every OSP skill resolves `scripts/...`
  and `templates/...` against it; `/osp-init` records and validates the path.
- Ship hooks inside the plugin for hosts whose plugin format supports hooks;
  keep `osp_install.py` as the writer for hosts that do not, without double
  firing.
- Detect legacy Trae/Claude plugin artifacts and report a migration path; never
  delete them silently.
- Verify manifests and hook adapters with golden tests plus smoke tests on the
  hosts available on this machine.

**Non-goals**

- Publishing to any official marketplace, or building a new package manager.
- Moving `scripts/` or `templates/` into skill folders, or fragmenting the
  bundle into separately managed skills.
- Changing roles, the board, worklogs, gates, or workflow semantics.
- Auto-deleting legacy plugin directories or hooks.
- Synthesizing a project-level plugin install for hosts that do not support
  one.
- Starting a server, database, console, or terminal CLI.

## Problem definition — agreed decisions

1. **Bundle, not skills**: one repository = one plugin bundle. `npx skills` is
   not the primary channel; host-native plugin/extension installers are.
2. **No migration**: `scripts/` and `templates/` stay at the bundle root. The
   superpowers install model is the reference; no official marketplace upload.
3. **Path contract**: the SessionStart injection defines OSP_ROOT; skill files
   keep their `scripts/...` and `templates/...` references and resolve them
   against it. Claude Code may also use `${CLAUDE_PLUGIN_ROOT}`; other hosts use
   the injected OSP_ROOT. `/osp-init` records and validates `osp_root`.
4. **Scopes**: honor each host's native install scopes. Document user-level
   install everywhere; document project-level install only where the host
   supports it. Where no project-level install exists, document user-level
   only and do not synthesize one. OSP state and Git hooks remain
   project-level; project scope wins when both exist. User-scope hooks are
   no-ops outside OSP projects.
5. **Hosts**: Claude Code, Codex, Cursor, GitHub Copilot, Factory Droid,
   Gemini CLI, Qwen Code, Kimi Code, Hermes, OpenCode, Pi/Muse/Antigravity/
   Devin where their installers exist, Agent Plugins, and Trae/Trae CN through
   the local plugin registry.
6. **Hooks**: plugin-native hooks for Claude, Codex, CodeBuddy, Gemini, Qwen,
   Copilot and other hosts whose plugin format carries them; `osp_install.py`
   writes native configs for Trae, Kimi, Kiro, Windsurf and any host without
   plugin hooks. Git `pre-commit`/`commit-msg`/`post-commit` remain the
   universal gate.
7. **Legacy**: detection and reporting only. `--remove-legacy-plugin` must list
   absolute paths and require explicit confirmation.
8. **Roles**: manual creation; the installer does not seed role packages.
9. **Fallback**: only hosts that cannot install the whole bundle (skill-only
   installs) may receive a project-local `.osp/home/` materialization of
   `scripts/` and `templates/` from `/osp-init`; OSP_ROOT then points at that
   home. Whole-bundle installs never materialize.

## Acceptance criteria (parent integration)

- [x] The repository root remains the single bundle; no `scripts/` or
      `templates/` file is moved, and all host manifests carry the same version
      as `scripts/version.py`.
- [x] A documented install command exists for every host in the agreed matrix;
      each command installs from this repository without an official
      marketplace listing; user-scope and project-scope availability is stated
      per host; hosts without a project-level install are documented as
      user-only and receive no synthetic project-level path.
- [x] The OSP_ROOT rule is defined once by the SessionStart injection and
      validated by `/osp-init`; skills keep their `scripts/...` and
      `templates/...` references; `python <OSP_ROOT>/scripts/osp_attention.py
      status` succeeds from a foreign working directory.
- [x] Plugin-native hook manifests exist for hosts that support plugin hooks;
      `osp_install.py` writes hook configs only for hosts without them; no host
      receives duplicate OSP hooks; a bad commit is blocked in a fresh project
      by the installed Git hooks.
- [x] A user-scope install in a project without `.osp/config.json` produces no
      hook side effects; where a host has a native project-scope install, it
      activates hooks and state and overrides user scope; user-only hosts do
      not offer project scope and refuse it cleanly.
- [x] Legacy Trae/Claude plugin artifacts and old hook commands are detected
      and reported; no file is deleted without `--remove-legacy-plugin`;
      uninstall removes only OSP-managed entries.
- [x] Golden tests cover every manifest and hook adapter; the per-host install
      matrix is documented in README; the tests that can run on this machine
      (Trae CN at minimum) pass as smoke tests, and all others are labelled
      config-level verification.
- [x] `python -m pytest`, the docs index check, and `osp_sad_check.py` pass
      after write-back; no server, database, console, or terminal CLI is used.

## Child index

Decomposed after the ADR was accepted on 2026-12-07. One parent branch:
`feat/K74-plugin-installation`.

| Child | Type | Size | Covers | Verify | Depends on | Spec |
|---|---|---|---|---|---|---|
| K75 | Feature | T-medium | Parent criterion 3; ADR §4 + amendment | foreign-cwd OSP_ROOT test; install.json validation | — | [2026-12-07-osp-root-path-contract.md](2026-12-07-osp-root-path-contract.md) |
| K76 | Feature | T-medium | Parent criteria 1, 2, 7; ADR §1, §2, §8 | manifest golden tests; version consistency | — (after K75 in commit order) | [2026-12-07-host-manifest-matrix.md](2026-12-07-host-manifest-matrix.md) |
| K77 | Feature | T-medium | Parent criteria 4, 5; ADR §3, §5, §7 | scope refusal; duplicate-hook; no-role tests | K75, K76 | [2026-12-07-installer-native-scopes.md](2026-12-07-installer-native-scopes.md) |
| K78 | Feature | T-medium | Parent criteria 6, 7, 8; ADR §6, §8 | legacy report; Trae/Claude smoke; docs checks | K77 | [2026-12-07-legacy-migration-verification.md](2026-12-07-legacy-migration-verification.md) |

### Coverage

| Parent criterion | Child |
|---|---|
| 1 — bundle layout and one version | K76 |
| 2 — per-host install commands and scopes | K76 |
| 3 — OSP_ROOT path contract | K75 |
| 4 — plugin-native vs installer hooks, no duplicates, Git gate | K77 |
| 5 — user-scope inertness, project precedence | K77 |
| 6 — legacy detection and safe removal | K78 |
| 7 — manifest golden tests, matrix, smoke/config-level | K76, K78 |
| 8 — pytest, docs index, SAD checks | K78 |

## Open questions

None at the product level; the grilling session closed all decisions above.
Host-specific verification (for example whether a host exposes the skill
directory to the model) is a child-level risk with an owner, not an open
product question.

## Risks and assumptions

- Host installers change frequently; the manifest matrix is the maintenance
  surface and needs golden tests.
- Some hosts copy the bundle but do not expose a plugin-root variable to
  skills; the SessionStart OSP_ROOT injection is the mitigation.
- Trae project scope is skills-only; the full bundle install is user scope.
- Kimi and some hosts only support user-scope plugins; those hosts are
  documented user-only, and project state/Git hooks are still written, but no
  project-level plugin scope is synthesized.
- Legacy plugin copies may duplicate skill names; detection reports them, and
  deletion is explicit.

## Write-back check

- [x] One-way-door ADR accepted; SAD 05, 06, 07, 09 and `views/data-and-state.md` updated
- [x] Change-level TRD added (standard/full) for the install and hook contracts
- [x] README install matrix and migration notes updated
- [x] `python scripts/osp_docs_index.py rebuild` and `check` pass
- [x] `python scripts/osp_sad_check.py` passes; tests are green

## Integrated acceptance

All four children are done on `feat/K74-plugin-installation`.

| Child | Evidence | Commits |
|---|---|---|
| K75 OSP_ROOT path contract | `tests/test_osp_root_path.py` 4 passed | baf394d, 1296651, 693f920 |
| K76 host manifest matrix | `tests/test_host_manifests.py` 6 passed | 5f15bbc, fa555d6, 7342872 |
| K77 installer scopes and hooks | `tests/test_install_scopes.py` 10 passed | 5c7f1a5, 02b33b4, cf56857 |
| K78 legacy migration and verification | `tests/test_install_migration.py` 5 passed | 564c4f2, 07a8a10, dd64a06 |

- Full suite: 324 passed, 2 skipped.
- Docs index: 177 entries OK; `osp_sad_check.py`: 15 files, version 0.3.1, OK.
- Trae CN: installer wrote the host hook config; foreign-cwd hook verification PASS.
- Claude Code: plugin-native `hooks/hooks.json` is present; OSP_ROOT foreign-cwd hook smoke PASS; host launch is not available in this environment.
- Other hosts: config-level manifest verification, as declared.

## Document review

- Reviewer: independent document review (K74)
- First pass: CONDITIONAL — three High findings: an invented root `VERSION`
  artifact; `~/.osp/` treated as a second cross-project home; the hook command
  form and duplicate-hook handling were undecided.
- Fixes: version sources are `scripts/version.py` + `pyproject.toml`; user
  scope is the host user-level plugin location and `~/.osp/attention.jsonl`
  remains the only cross-project state; plugin-native hooks use host root
  tokens, installer hooks use OSP_ROOT-anchored absolute paths recorded in
  `.osp/install.json`, with duplicate detection; `views/data-and-state.md` was
  added to the SAD impact set.
- Second pass: PASS — no Blocker/High; evidence checked against scan receipt
  `c15f70c`; ADR plain-language summary present (~126 words); the full-tier TRD
  has 15 chapters and stays within 1200 words.
- Native-scope refinement (client): installation follows the superpowers README
  per-host commands; user-level is documented everywhere; project-level only
  where the host natively supports it; user-only hosts are documented and no
  project-level plugin scope is synthesized. Re-review: PASS, no remaining
  material findings.
- Remaining: host verification is config-level except Trae CN and Claude Code,
  which get real smoke tests during child delivery.
