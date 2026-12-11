---
name: serena
description: '[Design & refactoring] Optional read-only code-intelligence advisory. Summarizes Serena''s full tool catalog (symbol, JetBrains, command, config, file, memory, project-query, REPL, workflow) and every official special guide (C/C++, Unreal Engine, GDScript, Groovy, OCaml, Scala, custom agents, external language servers, ChatGPT/MCPO) into operating rules: query symbols, references, and diagnostics before reading whole files; all edits stay in the normal file editor; fall back to file reads + grep when the MCP is absent. Not a workflow, not a gate, not a replacement for tests, review, or the OSP documents.'
---

# Serena Code Intelligence

## Overview

Serena is an optional MCP server that puts language servers (LSP, JetBrains, or
the Oraios IDE) behind a project-based interface. It answers "where is this
defined, who references it, and what breaks if I change it" from symbol data
instead of whole-file reads. It has two client interfaces: one tool per
operation, and a Python REPL that composes operations in a single call.

OSP posture:

- **Optional** (K85): the fallback is file reads + grep; a missing Serena means
  `none`, never `BLOCKED`.
- **Read-only**: Serena answers questions; edits always use the normal file
  editor.
- **Agent-invoked**: no user trigger; roles and other skills load this page when
  code intelligence helps.
- **Strong default, non-gate**: when the MCP is present and the target is a
  symbol, query first; when it is absent or unreliable, fall back without
  ceremony.

This skill owns no gate, board row, Spec, commit, merge, or acceptance step.

## Session start

1. Detect it without reading the full inventory:
   `python scripts/osp_capabilities.py --find serena --kind mcps`.
2. Call `initial_instructions` once, then `activate_project` with the repository
   root. Single-project hosts (`ide`, `claude-code`) may disable
   `activate_project` and take `--project` at startup instead.
3. Call `get_current_config` to learn which tools and modes are actually
   enabled. Only a subset is available, optional tools are off by default, and
   hosts usually prefix names (for example `mcp__serena__find_symbol`).
4. A project is a directory with settings in `.serena/project.yml` and local
   overrides in `.serena/project.local.yml`. `serena project index` pre-caches
   symbols once; later edits update the index automatically. Index shards live
   under `.serena/.cache`.
5. Project creation, indexing, onboarding, and `.serena/` configuration are
   environment setup. Do not perform them inside a work item.

Onboarding may write memories on first use, so never run `onboarding` during a
work item; read existing memories only, and never write memories that duplicate
`docs/` — the repository documents are the truth.

## Tool catalog

All official tools, grouped as the official tools page groups them. "Use" means
allowed in OSP and read-only; "Out" means the tool exists but OSP never calls it.

### Symbol tools (LSP backend)

| Tool | Purpose | OSP |
|---|---|---|
| `get_symbols_overview` | Top-level symbols in one file | Use before reading a large file |
| `find_symbol` | Global or local symbol search | Use, with a small depth and a `relative_path` when possible |
| `find_declaration` | Declaration from an occurrence matched by regex | Use |
| `find_implementations` | Implementations of a symbol | Use |
| `find_referencing_symbols` | Symbols that reference a symbol | Use for impact and blast radius |
| `get_diagnostics_for_file` | Diagnostics grouped by symbol | Use after edits and for root cause |
| `get_diagnostics_for_symbol` (optional) | Diagnostics for a symbol and optionally its referrers | Use when enabled |
| `insert_after_symbol`, `insert_before_symbol` | Insert content around a symbol | Out — mutation |
| `replace_symbol_body` | Replace a symbol's definition | Out — mutation |
| `rename_symbol` | Rename across the codebase | Out — mutation |
| `safe_delete_symbol` | Delete when unreferenced | Out — mutation |
| `restart_language_server` (optional) | Restart the backend | Out — environment recovery, not work-item work |

### JetBrains tools (optional, JetBrains backend only)

Available only when Serena runs against a JetBrains IDE; the `lsp` tools are the
default elsewhere. Read-only members: `jet_brains_find_symbol`,
`jet_brains_find_declaration`, `jet_brains_find_implementations`,
`jet_brains_find_referencing_symbols`, `jet_brains_get_symbols_overview`,
`jet_brains_type_hierarchy`, `jet_brains_list_inspections`,
`jet_brains_run_inspections`.
Execution and mutations are out: `jet_brains_debug` (run configs, breakpoints,
stepping, evaluation), `jet_brains_inline_symbol`, `jet_brains_move`,
`jet_brains_rename`, `jet_brains_safe_delete`.

### Command tools

`execute_shell_command` — out. OSP has its own shell discipline; Serena must not
run commands.

### Config tools

`activate_project` and `get_current_config` are used at session start.
`open_dashboard` and `remove_project` are environment operations and stay out of
a work item.

### File tools

Read-only: `read_file`, `search_for_pattern`, `find_file`, `list_dir`.
Out (writes): `create_text_file`, `replace_content`, `replace_in_files`,
`replace_lines` (optional), `insert_at_line` (optional), `delete_lines`
(optional).

### Memory tools

Read-only: `list_memories`, `read_memory`.
Out (writes): `write_memory`, `edit_memory`, `rename_memory`, `delete_memory`.
Memories are optional context; the repository documents are the truth.

### Project-query tools (optional)

`list_queryable_projects` and `query_project` read another project when the
environment explicitly allows it. Use only for a named external project; never
as a substitute for the active repository.

### REPL tools (optional, BETA)

`serena_repl` executes Python that calls Serena operations through the `s`
entrypoint. Facades: `lsp` (symbol operations), `jb` and `ide` (IDE-backed
equivalents), `cfg` (config and dashboard), `fs` (read, find, list, search),
`edit` (mutations — out), `mem` (reads allowed, writes out). Within `lsp`, `jb`,
and `ide`, use only the read operations; these are out: `lsp.rename_symbol`,
`lsp.safe_delete_symbol`, `jb`/`ide` rename, move, inline, safe-delete, and
`jb.debug_eval`/`ide.debug_eval`. Compose "find the symbol, inspect members,
list references" into one call and return only the needed result. Official
advantages: composition, context economy, results as objects, progressive
disclosure, reuse within a session, and dynamic adaptation.

### Workflow tools

`initial_instructions` — read once at session start.
`onboarding` — environment setup only, never in a work item.
`serena_info` (optional) — advanced topics on demand; use it instead of loading
a full manual.

## Query patterns

- Broad then narrow: `get_symbols_overview` → `find_symbol` with a small depth →
  references. Fetch signatures before bodies.
- Prefer name paths over regex; `search_for_pattern` is for text that is not a
  symbol.
- Pass `relative_path` when the backend lacks a workspace symbol index; an
  unscoped search can visit every file or every translation unit.
- Batch related questions in one `serena_repl` call; keep large intermediate
  results in the runtime.
- After an edit made with the normal editor, run diagnostics and the route's
  tests. A clean symbol query is not proof of behavior.
- A suspicious or empty result is a reason to check the language setup below and
  fall back, not to force the tool.

## Special guides

The official special guides, summarized for OSP use. They are environment
knowledge; applying them does not change the read-only rule.

### C/C++

Serena uses clangd (default, downloaded and managed automatically) or ccls
(manual, configured as `cpp_ccls`). Cross-file work needs `compile_commands.json`
at the repository root, with the C++ standard (`-std=...`) and include paths
(`-I`). clangd cannot handle relative paths there, so Serena rewrites them into
`.serena/compile_commands.json`; ccls handles relative paths itself. Files
created after the server starts are not indexed until they are opened or the
server restarts. Verify the database before trusting "no references".

### Unreal Engine 5

UE's UnrealBuildTool does not produce a compilation database by default. Build
the editor once so the `*.generated.h` headers exist, then obtain one of:

- UBT's clang database (`UnrealBuildTool.exe -mode=GenerateClangDatabase ...
  -OutputDir=<project dir>`), which needs the Visual Studio "C++ Clang tools
  for Windows" component and is the recommended route;
- an MSVC database (`-Compiler=VisualStudio2022`), which omits system includes;
  add a root `.clangd` with `_ALLOW_COMPILER_AND_STL_VERSION_MISMATCH` and a
  higher `-ferror-limit` to keep symbol trees intact;
- VSCode project files, which are empty for many installed-engine projects.

Regenerate the database only when adding a module or changing a `*.Build.cs`.
With a `.uproject`, the C/C++ backend skips `Binaries`, `DerivedDataCache`,
`Intermediate`, and `Saved` automatically. `GENERATED_BODY()` diagnostics can be
stale until the next build, and the first index can take minutes; prefer
`relative_path` for symbol searches on large projects.

### GDScript (Godot)

Serena connects to the Godot editor's built-in LSP over TCP 6008; the editor must
stay open with the project loaded, and `gdscript` must be in the project's
language list. Godot has no `workspace/symbol`, so an unscoped `find_symbol`
falls back to per-file `documentSymbol` requests: the first full scan can take
30–60 s or more. Pass `relative_path`, let the first scan cache, and restart
Serena if the editor closes. If the editor is not running, skip Serena and fall
back.

### Groovy

Support is incomplete and requires an external JVM Groovy language server JAR
configured through `ls_jar_path`, with optional `ls_java_home_path` and
`ls_jar_options`. A standard Gradle/Maven layout and a successful build give the
best results. Unless the environment already provides that JAR, treat Groovy as
unsupported and use the fallback.

### OCaml

Requires opam, `ocaml-lsp-server`, and `dune`; OCaml 5.1.0 is unsupported.
Cross-file references need OCaml ≥ 5.2, ocaml-lsp-server ≥ 1.23.0, and dune ≥
3.16.0, when Serena runs `dune build @ocaml-index`; otherwise references stay
file-local. It detects `.ml`, `.mli`, `.re`, and `.rei`. If references look
file-local, verify the versions before concluding "no callers".

### Scala

Metals is bootstrapped with Coursier, and the build must be importable through
BSP (Bloop or sbt's built-in BSP). Serena answers Metals' import/build prompts by
default (`auto_import_build: false` declines). The first run is as long as the
build, and navigation stays incomplete until a successful compile. Monorepos:
Metals needs build roots, so Serena scans up to three levels below the repository
root or uses `project_roots`. The first cross-file reference query waits for
indexing and can take as long as the compile (`indexing_timeout`,
`indexing_start_grace`, and `indexing_quiet_period` tune the bound). Multiple
Metals instances share Bloop and H2 AUTO_SERVER; stale locks default to
`auto-clean`. Do not read a slow or timed-out first query as "no references".

### Custom agents

The official reference integration is Agno: Serena can be driven as an agent
independent of MCP, and other frameworks need a small tool adapter. In the Agno
UI, tool execution does not ask for permission (the shell tool especially), so
tools must be disabled in project configuration. OSP does not build custom
agents: the host is already the agent, and this skill keeps the read-only set.

### External language servers

SolidLSP can register a custom language server through
`LanguageServerRegistry` / `ExternalLanguageServerId`, either programmatically
before Serena starts or through a `solidlsp.language_server_registration`
entry point in an installed Python package. The registered key then appears in
`language_servers`. This is environment setup, not work-item work; once
registered, the read-only tool rules still apply.

### ChatGPT via MCPO and Cloudflare Tunnel

The official guide exposes a local Serena server over HTTP with `mcpo`, tunnels
it with `cloudflared`, and connects it as a ChatGPT Custom GPT with bearer
authentication. It warns that the exposed agent can read and write files and run
arbitrary shell commands. OSP does not expose Serena remotely; if an environment
ever does, `execute_shell_command` must be disabled and `read_only: true` set
before exposure.

## OSP stages

| Stage | Use | Typical calls |
|---|---|---|
| Investigation / Bug root cause | Map the file, locate the failing symbol, trace callers and implementations, read diagnostics | `get_symbols_overview`, `find_symbol`, `find_referencing_symbols`, `get_diagnostics_for_file` |
| Refactor impact inventory | Record callers and implementations before the baseline and after each batch | `find_referencing_symbols`, `find_implementations`, `get_symbols_overview` |
| Implementation | Locate the seam; edit with the normal file editor | `get_symbols_overview`, `find_symbol` |
| Review | Read-only diagnostics and blast-radius checks; the diff and tests stay the evidence | `get_diagnostics_for_file`, `find_referencing_symbols` |
| Architecture scan | Build a `file:line` evidence map of modules, symbols, and references | `find_symbol`, `find_referencing_symbols` |

Skip Serena when the file is small, the target is documentation or
configuration, the language setup is absent or broken, or one file read is
cheaper than a query. Never use it to justify skipping the Spec, tests, or
review.

## OSP rules

- Missing MCP: record `none` and use file reads + grep; never install or
  configure Serena inside a work item.
- Read-only: never call the mutation tools, the write file tools, the shell
  tool, or the memory writes. Use the normal file editor.
- Edits keep the route's discipline: TDD RED/GREEN for a Feature or Bug, the
  behavior baseline for a Refactor, no behavior change in a Refactor.
- The reviewer stays read-only: diagnostics and reference checks, findings
  reported, never edits.
- Record real usage in the worklog evidence (`tool: serena` plus the query
  summary) only when it ran; never claim a query that did not happen.
- Serena results are pointers, not evidence; the evidence is the test or command
  output.

## Boundaries

- No workflow, user trigger, triage, board, Spec, commit, merge, or acceptance
  duty.
- No new dependency and no install step; no requirement that every role has it.
- No Serena writes and no project/environment setup inside a work item.
- No substitution for `osp-triage`, `osp-build`, `osp-code-review`, or the
  durable documents.

## Done and evidence

- The queries that answered the question, or the recorded fallback.
- Every code edit was made with the normal file editor and is followed by
  diagnostics and the route's verification.
- The worklog names the tool only when it actually ran.

## Source

Official entry points, consulted 2026-12-10:
<https://oraios.github.io/serena/01-about/035_tools.html> and
<https://oraios.github.io/serena/03-special-guides/000_intro.html>.
