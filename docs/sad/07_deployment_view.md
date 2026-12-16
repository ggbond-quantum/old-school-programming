---
type: sad
version: 0.6.1
applies_to: 0.6.1
---

# 07 Deployment View

> Up: [index.md](index.md) · Previous: [06 Runtime view](06_runtime_view.md) · Next: [08 Crosscutting concepts](08_crosscutting_concepts.md)

## Infrastructure level 1

OSP runs on a developer machine. There is no server, database, or always-on
process. The deployment units are the project repository, the repository-root
OSP bundle installed through a host's native plugin/extension command, Git
hooks, an optional Orca runtime, and the machine-local attention ledger.

```mermaid
flowchart TB
    subgraph Machine[Developer machine]
        subgraph Project[Project repository]
            Docs[docs/ + roles/ + skills/ + templates/ + scripts/]
            OSPState[.osp/ state + worklogs]
            Hooks[.git/hooks]
        end
        subgraph Plugin[Host plugin/bundle install]
            Bundle[OSP bundle: skills/scripts/templates]
        end
        subgraph Home[Home directory]
            Ledger[~/.osp/attention.jsonl]
        end
        subgraph Orca[Optional Orca runtime]
            Runs[Run / task / worker]
            Worktrees[Worker worktrees]
        end
        Host[Plugin hosts: Trae / Claude / Codex / Cursor / Gemini / Qwen / Kimi / Hermes / Factory / OpenCode]
    end
    Host -->|installs| Bundle
    Bundle -->|skills, hooks, scripts| Project
    Project -->|commit request| Hooks
    Hooks -->|archive| OSPState
    Project -->|reserve/release| Ledger
    Project -->|dispatch| Runs
    Runs --> Worktrees
    Worktrees -->|branch| Project
```

### Installation and scope

Each host installs the bundle directly from this repository with its own native
command; no official marketplace listing is required. User scope is
machine-wide; project scope is per repository and only where the host supports
it. User-only hosts are documented as such. Project state and Git hooks are
always project-level. Legacy plugin copies are detected and removed only with
`--remove-legacy-plugin --confirm-legacy-removal`.

### Quality and performance features

- **No service to keep alive.** Losing a process loses only in-flight execution,
  never truth.
- **Deterministic installs.** The plugin package is a directory tree with a
  versioned manifest; the installer copies and verifies it.
- **Offline-first.** The package ships skills, roles, templates, rules, and
  scripts; no network call is required to use the workflow.
- **Bounded state.** Runtime state is small JSONL/Markdown; the docs index and
  context digests are rebuildable.

### Mapping of building blocks to infrastructure

| Building block | Deployment unit | Notes |
|---|---|---|
| Document system | Project repository `docs/` | Committed; Git history is the change log. |
| Role packages | `roles/` + generated plugin `roles/` | Committed source; packaged for install. |
| Process skills | `skills/` + generated plugin `skills/` | Committed source; packaged for install. |
| Scripts | `scripts/` + generated plugin `scripts/` | Stdlib Python 3.12+. |
| Templates | `templates/` + generated plugin `templates/` | Canonical document stubs. |
| Runtime state | Project `.osp/` | Mostly gitignored; worklogs and board committed. |
| Global attention ledger | `~/.osp/attention.jsonl` | Machine-local; never project content. |
| Orca | Required external runtime | The only execution transport; when unavailable the agent reports the blocker and stops. |

## Infrastructure level 2

### Project repository layout

```text
<repo>/
├─ docs/                          # truth: durable documents
│  ├─ sad/                        # living architecture (this document)
│  ├─ adr/                        # decisions
│  ├─ prd/                        # product requirements
│  ├─ specs/                      # work-item acceptance
│  ├─ trd/                        # change-level technical requirements
│  ├─ algorithms/                 # algorithm notes
│  ├─ plans/                      # sequencing
│  └─ README.md                   # document-type contract
├─ roles/<id>/                    # role packages
│  ├─ SKILL.md
│  └─ SOUL.md
├─ skills/                        # process skills
├─ templates/                     # canonical document templates
├─ scripts/                       # deterministic stdlib tools
├─ experiments/K<n>-<slug>/       # experiment evidence
└─ .osp/
   ├─ roles/<id>/worklog.jsonl    # committed work ledger
   ├─ kanban.md                   # committed board
   ├─ inbox.jsonl                 # attention queue (transient)
   ├─ docs/index.jsonl            # derived docs index
   ├─ state.md                    # derived route-lead state
   ├─ plan.md                     # session checklist
   ├─ capabilities.md             # generated capability inventory
   ├─ context/                    # rebuildable digests and scans
   ├─ experiments/K<n>/runs/      # ignored raw experiment data
   ├─ commit-request.json         # gate input
   └─ commit-history/             # archived gate requests

~/.osp/attention.jsonl            # global attention ledger
```

### Installation

1. **Project hooks and config** — `python scripts/osp_install.py --target
   <project>` installs the three Git hooks and the host hook configuration, then
   verifies them. A missing hook is a gate-offline P0.
2. **Plugin package** — `python scripts/osp_package.py --install` builds the
   portable tree and copies it to
   `~/.trae-cn/plugins/local/old-school-programming/<version>/`. Sibling version
   directories are pruned after a successful install. The package ships
   `skills/`, `roles/`, `templates/`, `rules/`, `scripts/`, assets, and both
   plugin manifests.
3. **Project bootstrap** — `/osp-init` (bootstrap mode) or
   `python scripts/osp_bootstrap.py` records install steps and executes verify
   steps into `.osp/bootstrap/contract.md`; trajectory evidence is append-only
   and the whole `.osp/bootstrap/` directory is gitignored.
4. **Project state** — `python scripts/osp_init.py` creates or refreshes the
   `.osp/` layout and the context digests. It never overwrites customized roles
   on install.

### Execution transport

| Transport | Requirements | Truth |
|---|---|---|
| Orca worker + worktree | Orca CLI reachable | Files; Orca is reference |

Orca is the only execution transport. When the CLI is unreachable the agent
reports the blocker to the user and stops; the item stays `blocked` until Orca
returns ([ADR 2026-12-16](../adr/2026-12-16-orca-only-transport.md)).

### Platform and runtime

- Python **3.12+**; standard library for shipped scripts; `pytest` for tests.
- Git with hooks enabled; commit gate fails closed.
- Windows is the primary host (PowerShell 5 compatible), with macOS/Linux
  expected to work.
- Orca is required. TopoCodology, when used, is an external CLI.
- The plugin host supplies the chat UI, model access, and skill loader.

### Release procedure

1. Bump `scripts/version.py`, `pyproject.toml`, and `uv.lock` together.
2. Update `version` and `applies_to` in every `docs/sad/**.md` file to the same
   version.
3. Run `python scripts/osp_sad_check.py` and require exit code 0.
4. Run the full test suite (`uv run pytest -q` or `.venv/Scripts/python -m
   pytest -q`), then `python scripts/osp_docs_index.py rebuild` and `check`.
5. Run `python scripts/osp_watchdog.py check --strict` for gate, index, board,
   attention, and worktree health.
6. Rebuild and install the plugin package for the new version.
7. Record the release in the worklog; the SAD check result is the release
   evidence that the architecture document matches the software.

A trivial change that does not alter architecture still bumps the version, but
the release checklist records "no architecture change" and the SAD check only
confirms the version pair.

### Upgrade and rollback

- **Plugin upgrade:** the package builder writes a new version directory and
  prunes sibling versions after success; the previous version remains until the
  new one is verified.
- **Managed reinstall:** the installer uses an in-place managed reinstall with a
  sibling backup, then restores the backup on failure. It never overwrites
  customized role packages.
- **Migration:** legacy worklog lines are not rewritten; missing fields are
  treated as `legacy/unknown`. `.osp/roles.db` was removed in K81. Legacy documents are
  marked `legacy` in the docs index.
- **Rollback:** reinstall the previous version directory and restore the backup;
  documents and worklogs are append-only, so rollback never rewrites history.

### Security and trust boundaries

- Single-user, local-first: no server, no remote API, no authentication layer.
- The machine-local attention ledger contains scheduling metadata only.
- Documents, tickets, and worklogs must not contain secrets.
- The commit gate fails closed; the merge gate never auto-merges.
- The plugin host is trusted to load skills and roles; the repository is trusted
  to supply them. No third-party runtime code is imported by shipped scripts.

## Related views

- Runtime flows: [06 Runtime view](06_runtime_view.md)
- State and file contracts: [views/data-and-state.md](views/data-and-state.md)
- Risks in the deployment model: [11 Risks and technical debt](11_risks_and_technical_debt.md)
