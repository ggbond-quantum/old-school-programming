# Serena Tools and API

Serena exposes the same functionality through two interfaces, selected in its
global configuration:

- **Tools (classic)**: every operation is a separate MCP tool.
- **REPL** (Serena v2, optional, BETA): one `serena_repl` tool executes Python
  that calls the operations through the `s` entrypoint and its facades.

In both interfaces only a subset is enabled in a given configuration, and
optional operations are off by default. This page catalogs the official surface
and marks what OSP may call. "Use" means allowed and read-only; "Out" means the
operation exists but OSP never calls it.

## Symbol tools (LSP backend)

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

## JetBrains tools (optional, JetBrains backend only)

Available only when Serena runs against a JetBrains IDE; the `lsp` tools are the
default elsewhere. Read-only members: `jet_brains_find_symbol`,
`jet_brains_find_declaration`, `jet_brains_find_implementations`,
`jet_brains_find_referencing_symbols`, `jet_brains_get_symbols_overview`,
`jet_brains_type_hierarchy`, `jet_brains_list_inspections`,
`jet_brains_run_inspections`.

Execution and mutations are out: `jet_brains_debug` (run configs, breakpoints,
stepping, evaluation), `jet_brains_inline_symbol`, `jet_brains_move`,
`jet_brains_rename`, `jet_brains_safe_delete`.

## Command tools

`execute_shell_command` — out. OSP has its own shell discipline; Serena must not
run commands.

## Config tools

`activate_project` and `get_current_config` are used at session start.
`open_dashboard` and `remove_project` are environment operations and stay out of
a work item.

## File tools

Read-only: `read_file`, `search_for_pattern`, `find_file`, `list_dir`.

Out (writes): `create_text_file`, `replace_content`, `replace_in_files`,
`replace_lines` (optional), `insert_at_line` (optional), `delete_lines`
(optional). All edits use the normal file editor.

## Memory tools

Read-only: `list_memories`, `read_memory`.

Out (writes): `write_memory`, `edit_memory`, `rename_memory`, `delete_memory`.
Memories are optional context; the repository documents are the truth.

## Project-query tools (optional)

`list_queryable_projects` and `query_project` read another project when the
environment explicitly allows it. Use only for a named external project; never
as a substitute for the active repository.

## REPL tools (optional, BETA)

`serena_repl` executes Python that calls Serena operations through the `s`
entrypoint. Facades:

| Facade | Domain | OSP boundary |
|---|---|---|
| `lsp` | Symbol operations on the language-server backend | Read operations only; `lsp.rename_symbol` and `lsp.safe_delete_symbol` are out |
| `jb` | JetBrains-backed equivalents | Reads only; rename, move, inline, safe-delete, and `jb.debug_eval` are out |
| `ide` | Oraios IDE-backed equivalents | Reads only; rename, move, inline, safe-delete, and `ide.debug_eval` are out |
| `cfg` | Configuration and dashboard | Session-start reads; dashboard is environment setup |
| `fs` | Project files as units: read, find, list, search | Read operations only |
| `edit` | Mutations inside existing files | Out — mutation |
| `mem` | Project memories | `list_memories`, `read_memory` allowed; writes and `mem.onboarding` out |
| `shell` | `shell.execute_shell_command` | Out |
| `ext` | External projects: `list_projects`, `project_context`, `read_project_context` | Use only for a named external project |

Compose "find the symbol, inspect members, list references" into one call and
return only the needed result. Official advantages: composition, context
economy, results as objects, progressive disclosure (details via `s.info(...)`),
reuse within a session, and dynamic adaptation. `s.lsp`/`s.jb`/`s.ide` are
mutually exclusive with the backend, and backend-specific facades may be
disabled.

## Workflow tools

`initial_instructions` — read once at session start.
`onboarding` — environment setup only, never in a work item.
`serena_info` (optional) — advanced topics on demand; use it instead of loading
a full manual.

## Source

Official tools page, consulted 2026-12-11:
<https://oraios.github.io/serena/01-about/035_tools.html>.
