# K96 grill — Serena code-intelligence skill

- Item: K96
- Tier: T-small
- Round: 1 (framing)
- Presentation: relay — PM presents its own round (`presented_by: pm`, `proxy: false`)
- Touch: 1 of 3

## Answers

| Q | Question | Options | Answer | Answer type | Rationale | Effect | Follow-up |
|---|---|---|---|---|---|---|---|
| Q1 | Serena 的编辑权限 | A read-only / B navigation + symbol edits / C refactor-only edits | A — read-only navigation | single choice | The pain is token cost from reading files; read-only retrieval solves it without LSP edit risk | The skill forbids `replace_symbol_body`, `insert_*`, `rename_symbol`, `safe_delete_symbol`, `replace_content`, `create_text_file`; all edits stay Read/Edit | none |
| Q2 | 技能的调用方式 | A agent-internal / B plus user entry / C no skill | A — agent-internal advisory | single choice | Matches "remind the bot"; keeps the task-2 skill split open | No user trigger; loaded by workflow/triage/build/refactor/engineer | none |
| Q3 | 规范强度 | A strong default non-gate / B soft reminder / C hard gate | A — strong default, non-gate | single choice | Reduces tokens while preserving the K85 optional-capability boundary | With the MCP present, query symbols before whole-file reads; missing MCP degrades to file reads + grep | none |

## Recorded assumptions

- Language guides: official links plus the language list (C/C++, GDScript,
  Groovy, OCaml, Scala) and key caveats; no per-language setup transcription
  (T-small scope, and the official guides are the source of truth).
- The Serena MCP is not installed in the current environment; the skill and all
  tests treat it as optional and unverified at runtime.

## Round status

`answered` — no blocking frontier remains. The Spec and the skill draft are
updated to the read-only, agent-internal, strong-default contract.
