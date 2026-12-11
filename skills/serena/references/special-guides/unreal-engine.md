# Unreal Engine 5 Setup Guide

Unreal Engine 5 C++ uses a macro-based reflection layer (`UCLASS`,
`UFUNCTION`, `UPROPERTY`, `GENERATED_BODY`) and engine types (`TArray`,
`TMap`). clangd handles them when it receives the compiler flags of the project
through `compile_commands.json` at the project root. UnrealBuildTool does not
produce this file by default.

## Prerequisites

- An Unreal Engine 5 C++ project built at least once, so the `*.generated.h`
  headers exist.
- No additional language server: Serena downloads clangd automatically.
- clangd never compiles; the database is only a list of flags.

## Routes to a compilation database

**Route 1 (recommended): UnrealBuildTool clang database.**

```text
<Engine>\Binaries\DotNET\UnrealBuildTool\UnrealBuildTool.exe -mode=GenerateClangDatabase \
  -project="<YourProject>.uproject" <YourProject>Editor Win64 Development \
  -OutputDir="<YourProject's directory>"
```

It emits clang-native commands with system-include paths. It needs the Visual
Studio component "C++ Clang tools for Windows" (not a separate LLVM download).
`-OutputDir` is required, otherwise the file lands in the engine root, and the
editor target must have been built once so the generated headers exist. After a
build, `-NoExecCodeGenActions` skips redundant codegen.

**Route 2 (no clang toolchain): MSVC database.** Append
`-Compiler=VisualStudio2022` to the same command. The entries omit
system-include paths, so clangd may not resolve standard headers and logs
`index may be incomplete` per file; symbol tools still work. To keep symbol
trees intact, add a root `.clangd`:

```yaml
CompileFlags:
  Add: [-D_ALLOW_COMPILER_AND_STL_VERSION_MISMATCH, -ferror-limit=200]
```

**Route 3 (situational): VSCode project files.** Run
`Build.bat -projectfiles -project="<YourProject>.uproject" -game -VSCode` and
use `.vscode/compileCommands_Default.json`. On an installed engine with the
project outside the engine tree this file is often `[]`; verify it is a
non-empty array, otherwise use Route 1 or 2. Building in Rider never produces
the database.

## Regeneration and startup

Regenerate only when adding a module or changing a `*.Build.cs`. clangd watches
`compile_commands.json` and reloads; Serena reads it only at startup, so
restart the MCP after creating or replacing it. With a `.uproject` present, the
C/C++ backend skips `Binaries`, `DerivedDataCache`, `Intermediate`, and
`Saved` automatically; add further paths to `ignored_paths`.

## Known behavior

- `GENERATED_BODY()` expands using its line number, so diagnostics can be stale
  until the next build regenerates headers; symbol operations keep working.
- The first index of a large project takes minutes; results are incremental
  afterwards, cached under `.serena/.cache`.
- New `UFUNCTION`/`UCLASS` declarations need a build before their generated
  headers exist.
- Prefer `relative_path` in `find_symbol`: an unscoped search visits every
  translation unit, and UE files pull in large engine headers.
- `Indexed ... (N symbols)` is success; a following `Failed to compile` means
  clangd indexed through errors. Raise `-ferror-limit` if symbol trees look
  truncated.
- After changing the database, delete `.serena/.cache` so the index is rebuilt
  with the new flags.

## OSP use

A symbol overview of a `UCLASS` header should list its `UFUNCTION` methods and
`UPROPERTY` fields, and references should resolve to `Source/` only. If not,
the database or cache is wrong; fall back instead of trusting empty results.

## Source

Official Unreal Engine setup guide, consulted 2026-12-11:
<https://oraios.github.io/serena/03-special-guides/unreal_engine_setup_guide_for_serena.html>.
