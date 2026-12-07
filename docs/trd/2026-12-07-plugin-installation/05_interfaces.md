# 05 Interfaces and data

- **CLI:** `osp_install.py --scope user|project --agents auto|all|<list> --user-hooks --remove-legacy-plugin --dry-run --json`; the default is the host's native scope; `--scope project` must be explicit and is refused cleanly for user-only hosts.
- **Matrix:** superpowers-style: one native command per host from repo; rows marked user, project, or user-only.
- **OSP_ROOT:** the SessionStart injection defines OSP_ROOT; skills keep their `scripts/...`/`templates/...` references and resolve them against it. Claude may also use `${CLAUDE_PLUGIN_ROOT}`; `/osp-init` validates `osp_root`. No materialization except skill-only `.osp/home/`.
- **Hooks:** installer-written hosts are Trae, Codex, Gemini, Qwen, and Factory; Claude and Cursor are plugin-native and recorded in `plugin_native`, never double-written. OSP commands in an existing config are refreshed, not duplicated.
- **Hooks:** plugin-native hooks use an expandable root token (for example `${CLAUDE_PLUGIN_ROOT}`) or relative path; installer-written hooks use OSP_ROOT-anchored absolute paths recorded in `.osp/install.json`, verified from foreign cwd.
- **Duplicates:** installer records OSP entries, skipping configs already carrying one.
- **Gap:** `osp_init.py` reads `--root`/env/cwd, never `.osp/install.json`.
- **Manifests:** Claude marketplace/plugin; Agent Plugins; Gemini/Qwen; Trae plugin; Codex/Cursor/Copilot/Factory; Kimi/Hermes/OpenCode; verify at implementation.
