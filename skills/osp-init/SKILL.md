---
name: osp-init
description: 'Initialize OSP — build the .osp/ state directory, a distilled git summary, a directory-level module graph (mermaid), and an honest receipt. Use on first entry to a project or to refresh the architecture view.'
---

# OSP Init

Perform the following:

1. Run `python scripts/osp_init.py` (a local L0 analysis — zero dependencies, always runs).
2. Read the command's output summary and present to the user:
   - The three-line status (current task / last action / next step)
   - Key structure points (directories found and their entry counts)
   - The location of `.osp/context/architecture.md` — the module graph is directory-level; the mermaid diagram renders in Markdown preview
3. State the analysis boundary honestly: L0 covers file structure and git history distillation only — **no dependency analysis was performed**. For a dependency graph, archex can be connected later (L1; on Windows it requires WSL).
4. If `.osp/` already exists, say this is a refresh operation, then run it anyway (the script is idempotent).
5. After initialization, mention two optional actions: `/osp-status` to inspect state at any time; `/osp-arm` to switch enforcement modes once familiar.

Keep the output compact — do not expand the architecture graph; the user will open the file when interested.
