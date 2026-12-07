# 07 File safety

## Deletion protection

- Never delete outside `managed_files`; `--remove-legacy-plugin` lists paths, needs confirmation.
- Uninstall keeps `.osp/`, roles, board, worklogs, user entries.

## Paths

- User-home writes only with `--user-hooks`: host plugin root, user config; absolute paths generated, listed, backed.
- Project writes stay under `<project>/.osp/`, `.trae/`, `.git/hooks/`.
- Back up `hooks.json`, Git hooks to timestamped siblings.
- Quote paths; survive spaces, backslashes on PowerShell 5, Git Bash.

## Sandbox

Reads reach bundle and project; outside writes need `--user-hooks`, else refuse.
