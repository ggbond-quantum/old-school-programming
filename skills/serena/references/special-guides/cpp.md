# C/C++ Setup Guide

Serena supports two C/C++ backends: clangd (default, downloaded and managed
automatically) and ccls (manual installation). Both need a compilation database
for cross-file references; the JetBrains plugin needs none of this.

## compile_commands.json

Place `compile_commands.json` at the repository root. For reliable cross-file
reference finding it must include:

- the language standard flags, for example `-std=c++17`;
- every include path as `-I` flags.

## clangd

Serena downloads and manages clangd. clangd does not handle relative paths in
`compile_commands.json`, so Serena rewrites them to absolute paths and writes
the transformed database to `.serena/compile_commands.json`. Customize that
location in `.serena/project.yml`:

```yaml
language_servers:
  - cpp
ls_specific_settings:
  cpp:
    compile_commands_dir: custom/rel/path  # defaults to .serena
```

A specific clangd build can be selected through the language-server-specific
settings.

## ccls

ccls is installed manually (distribution package or `choco install ccls`), is
sometimes faster, and handles relative paths itself: no transformed database is
written. Configure it by replacing `cpp` with `cpp_ccls` in `language_servers`:

```yaml
language_servers:
  - cpp_ccls
```

## Known limitation

Files created by external mechanisms after the language server starts are not
indexed automatically. Cross-file references to a new file fail until the file
is opened by the server (for example through a symbol lookup in it), or until
`compile_commands.json` is updated and the server is restarted.

## OSP use

Verify the database exists and covers the file before trusting a "no
references" answer. If the database is missing or stale, record the fallback to
file reads + grep instead of forcing the tool.

## Source

Official C/C++ setup guide, consulted 2026-12-11:
<https://oraios.github.io/serena/03-special-guides/cpp_setup.html>.
