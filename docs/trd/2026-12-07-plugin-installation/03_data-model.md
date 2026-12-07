# 03 Data model

## State files and entities

- `.osp/config.json`: `version`, `osp_root`, `project_id`, `scope`.
- `.osp/install.json`: above plus `agents`, `hooks`, `git_hooks`, `managed_files`.
- User scope: host user-level plugin location; `~/.osp/attention.jsonl` only cross-project state (SAD 05).
- `scope` is per host, native; user-only hosts record `user`, no synthetic project scope.
- `.osp/home/`: skill-only fallback.
- Legacy copies: no schema.
- Events: `ledger.jsonl`; errors: `hook-errors.log`.

## Lifecycle

| Entity | Writer | Winner |
|---|---|---|
| `config.json` | install | project |
| `install.json` | installer | latest |
| `ledger.jsonl` | hook | append |
| `.osp/home/` | init | bundle |
