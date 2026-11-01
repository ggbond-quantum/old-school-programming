---
name: osp-init
description: 'Initialize OSP — build the .osp/ state directory, a distilled git summary, a directory-level module graph (mermaid), a native capability handoff table, and an honest receipt. Use on first entry to a project or to refresh the architecture view.'
---

# OSP Init

Perform the following:

1. Run `python scripts/osp_init.py` (a local L0 analysis — zero dependencies, always runs). It also bootstraps `.osp/kanban.md` as a canonical empty board when missing, and never overwrites an existing board.
2. Report the capability handoff table it writes:
   - Path: `.osp/capabilities.md`
   - Source counts: project / user / builtin / plugin skills, plugins, MCP servers, CLIs
   - Missing capability domains (empty is fine)
   The table is regenerated on EVERY run: the script always rescans and overwrites it — never skip this step because the file already exists.
3. Read the command's output summary and present to the user:
   - The three-line status (current task / last action / next step)
   - Key structure points (directories found and their entry counts)
   - The location of `.osp/context/architecture.md` — the module graph is directory-level; the mermaid diagram renders in Markdown preview
4. State the analysis boundary honestly: L0 covers file structure, git history distillation, and a filesystem/config capability scan only — **no dependency analysis and no network were performed**. For a dependency graph, archex can be connected later (L1; on Windows it requires WSL).
5. If `.osp/` already exists, say this is a refresh operation, then run it anyway (the script is idempotent).
6. After initialization, mention two optional actions: `/osp-status` to inspect state at any time; `/osp-arm` to switch enforcement modes once familiar.

Runtime observation is separate from initialization: when an installed runtime is available, run `osp version`; in a repo checkout, run `python cli/osp.py version`, and report the result. This observation does not install, reinstall, or upgrade OSP. Only when the user explicitly requests Trae integration, use `osp install <project> --agent trae` (`trae` is currently the only supported agent).

Keep the output compact — do not expand the architecture graph; the user will open the file when interested.
