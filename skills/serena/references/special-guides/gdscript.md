# GDScript (Godot) Setup Guide

Serena does not launch a separate GDScript language server. It connects over TCP
to the LSP server that the Godot editor itself runs, so the editor must already
be open with the project loaded before Serena starts.

## Prerequisites and setup

- Godot 3.x or 4.x installed; a project with `project.godot` at the root.
- The built-in language server is on by default: **Editor → Editor Settings →
  Network → Language Server**, port **6008** for both Godot 3 and 4.
- Add `gdscript` to the project's Serena configuration:

```yaml
# .serena/project.yml
languages:
  - gdscript
```

Serena reads `config_version` from `project.godot` to detect the major version
(`5` → Godot 4, `4` → Godot 3). An unknown value only logs a warning; the port
is the same.

## Using Serena with GDScript

- Serena recognizes `.gd` and `.gdscript` files; the LSP language id is
  `gdscript`.
- The editor must stay open for the whole session. Closing it breaks the TCP
  connection; restart Serena after reopening the editor.

## Performance

Godot's LSP does not implement `workspace/symbol`. A workspace-wide
`find_symbol` without `relative_path` therefore falls back to a
`documentSymbol` request for every `.gd` file. The first full scan can take
30–60 s or more; results are cached on disk afterwards.

- Pass `relative_path` whenever possible.
- Let the first full scan complete.

## Advanced configuration

```yaml
ls_specific_settings:
  gdscript:
    port: 6008          # TCP port the editor listens on (default 6008)
    request_timeout: 30.0  # seconds per LSP response (default 30.0)
```

## OSP use

If the editor is not running or the connection is lost, skip Serena and fall
back to file reads + grep. A slow first scan is not evidence of missing
references.

## Source

Official GDScript setup guide, consulted 2026-12-11:
<https://oraios.github.io/serena/03-special-guides/godot_gdscript_setup_guide_for_serena.html>.
