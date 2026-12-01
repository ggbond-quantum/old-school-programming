---
name: osp-init
description: 'Initialize OSP — build the .osp/ state directory, a distilled git summary, a directory-level structure map (mermaid), a native capability handoff table, and an honest receipt. Use on first entry to a project or to refresh the architecture view.'
---

# OSP Init

Perform the following:

1. Run the local init script `python scripts/osp_init.py` (zero dependencies, always runs). It also bootstraps `.osp/kanban.md` as a canonical empty board when missing, and never overwrites an existing board.
2. Report the capability handoff table it writes:
   - Path: `.osp/capabilities.md`
   - Source counts: project / user / builtin / plugin skills, plugins, MCP servers, CLIs
   - Missing capability domains (empty is fine)
   The table is regenerated on EVERY run: the script always rescans and overwrites it — never skip this step because the file already exists.
3. Read the command's output summary and present to the user:
   - The three-line status (current task / last action / next step)
   - Key structure points (directories found and their entry counts)
   - The location of `.osp/context/architecture.md` — the structure map is directory-level; the mermaid diagram renders in Markdown preview
4. State the analysis boundary honestly: L0 covers file structure, git history distillation, and a filesystem/config capability scan only — **no dependency analysis and no network were performed**. For an import-level graph, use the external TopoCodology CLI (`topo graph --root .`); archex remains an optional L1 seam.
5. If `.osp/` already exists, say this is a refresh operation, then run it anyway (the script is idempotent).
6. After initialization, mention two optional actions: `/osp-status` to inspect state at any time; `/osp-arm` to switch enforcement modes once familiar.

Keep the output compact — do not expand the architecture graph; the user will open the file when interested.
