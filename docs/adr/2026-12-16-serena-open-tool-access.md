---
id: adr-2026-12-16-serena-open-tool-access
type: adr
work_item: K139
status: accepted
supersedes: null
owner: client
created: 2026-12-16
---

# ADR: Serena's full toolset opens for OSP use; only memory writes stay closed

## Plain language summary

Serena is installed to make coding faster, so OSP no longer tells agents to use
only its queries. With the Serena MCP present, agents may also use its symbol
mutations (rename, replace body, insert, safe delete), file writes, shell tool,
and JetBrains debug tools. Every such edit still follows the same route rules:
TDD or behavior baseline, git diff review, and test evidence. The only closed
group is memory writes (and `onboarding`, which writes memories); reading
memories stays available. The normal file editor remains valid, the fallback
remains file reads + grep, and a missing Serena never blocks a work item.

## Context

The K96 Serena code-intelligence Spec fixed an advisory, agent-invoked,
optional posture with a read-only tool boundary: queries were allowed and
mutations, writes, shell, and debugging tools were marked out of bounds. In
practice that removed the efficiency gain Serena exists for — symbol-level
rename and replace, precise insert/delete, diagnostics-driven edits, and
debugging — while OSP already enforces edit safety through its own route and
role discipline (TDD/behavior baseline, reviewer read-only, git diff and tests
as evidence). The client directed that everything except memory-related tools
be opened.

## Decisions

1. **Open all non-memory tools.** Symbol queries and mutations, diagnostics,
   file read/write tools, `execute_shell_command`, JetBrains mutations and
   `jet_brains_debug`, environment operations, and every REPL facade except
   `mem` writes are usable under OSP's normal role and edit rules.
2. **Keep the memory boundary.** `write_memory`, `edit_memory`,
   `rename_memory`, `delete_memory`, and `onboarding` stay closed inside a work
   item; `list_memories`/`read_memory` remain available as optional context,
   with repository documents as the truth.
3. **Keep the role rules, not tool bans.** The reviewer role stays read-only;
   the engineer's Serena edits follow the same TDD/baseline/diff/test evidence
   discipline as editor edits.
4. **Keep the advisory posture.** Serena remains optional and agent-invoked;
   the normal file editor and file reads + grep remain valid alternatives, and
   a missing Serena still means `none`, never `BLOCKED`.

This ADR supersedes the read-only tool restriction of the K96 Serena
code-intelligence Spec; every other part of that Spec stands.

## Alternatives

- **Keep the read-only boundary**: rejected; it disables the symbol-level
  editing and debugging that justify installing Serena while adding no safety
  the route rules do not already provide.
- **Open everything including memories**: rejected; memories duplicate and can
  drift from repository documents, and `onboarding` writes them as a side
  effect.
- **Open only LSP mutations, keep shell and debug banned**: rejected; shell and
  debugging are ordinary engineering tools whose actions are already governed
  by the same command and evidence rules as the host shell.

## Consequences

- `skills/serena/SKILL.md`, `references/serena.md`, and
  `references/tools-and-api.md` describe the full toolset with only memory
  writes closed; the official special guides and repo docs lose the
  read-only wording.
- Engineers can use Serena end-to-end for symbol queries, edits, shell, and
  debugging; edits remain visible in git diff and must pass diagnostics and
  route verification.
- Tests assert mutations are usable and memory writes stay closed.
