# Serena Code Intelligence

## Overview

Serena is an optional MCP server that puts language servers (LSP, JetBrains, or
the Oraios IDE) behind a project-based interface. It answers "where is this
defined, who references it, and what breaks if I change it" from symbol data
instead of whole-file reads. Both interfaces expose the same operations for the
most part: one MCP tool per operation (classic) and a Python REPL
(`serena_repl`) that composes operations in one call. The full inventory is in
[`tools-and-api.md`](tools-and-api.md).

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
- A suspicious or empty result is a reason to check the language guide below and
  fall back, not to force the tool.

## OSP stages

| Stage | Use | Typical calls |
|---|---|---|
| Investigation / Bug root cause | Map the file, locate the failing symbol, trace callers and implementations, read diagnostics | `get_symbols_overview`, `find_symbol`, `find_referencing_symbols`, `get_diagnostics_for_file` |
| Refactor impact inventory | Record callers and implementations before the baseline and after each batch | `find_referencing_symbols`, `find_implementations`, `get_symbols_overview` |
| Implementation | Locate the seam; edit with the normal file editor | `get_symbols_overview`, `find_symbol` |
| Review | Read-only diagnostics and blast-radius checks; the diff and tests stay the evidence | `get_diagnostics_for_file`, `find_referencing_symbols` |
| Refactor discovery | Build a `file:line` evidence map of modules, symbols, and references for a refactor | `find_symbol`, `find_referencing_symbols` |

Skip Serena when the file is small, the target is documentation or
configuration, the language setup is absent or broken, or one file read is
cheaper than a query. Never use it to justify skipping the Spec, tests, or
review.

## Language setup

Each official special guide maps to one reference document. They are
environment knowledge; applying them does not change the read-only rule, and
none of the setup is work-item work.

| Language / topic | Reference | Load it when |
|---|---|---|
| C/C++ | [`special-guides/cpp.md`](special-guides/cpp.md) | clangd or ccls, `compile_commands.json`, C++ projects |
| Unreal Engine 5 | [`special-guides/unreal-engine.md`](special-guides/unreal-engine.md) | a `.uproject`, UBT, reflection macros |
| GDScript | [`special-guides/gdscript.md`](special-guides/gdscript.md) | Godot editor and `.gd` files |
| Groovy | [`special-guides/groovy.md`](special-guides/groovy.md) | a Groovy LS JAR is configured |
| OCaml | [`special-guides/ocaml.md`](special-guides/ocaml.md) | opam, dune, `.ml`/`.mli` |
| Scala | [`special-guides/scala.md`](special-guides/scala.md) | Metals, sbt, BSP builds |
| Agents, external servers, remote exposure | [`special-guides/integrations.md`](special-guides/integrations.md) | environment integration questions |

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

Official pages, consulted 2026-12-11:
<https://oraios.github.io/serena/01-about/035_tools.html> and
<https://oraios.github.io/serena/03-special-guides/000_intro.html>.
