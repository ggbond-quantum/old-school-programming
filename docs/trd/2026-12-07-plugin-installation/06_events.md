# 06 Events

| Event | Producer | Consumer | Writes |
|---|---|---|---|
| SessionStart | host | hook | `OSP_ROOT` |
| PreToolUse | adapter | policy | `ledger.jsonl` |
| PostToolUse | adapter | state | state |
| Stop | adapter | plan | `block` |
| Error | adapter | maintainer | `hook-errors.log` |

Plugin hooks use a root token or relative path; installer-written hooks use OSP_ROOT-anchored absolute paths in `.osp/install.json`. Adapters normalize payloads; unknown events return `{}`. Stop may return `{"decision":"block"}`; duplicates skipped.
