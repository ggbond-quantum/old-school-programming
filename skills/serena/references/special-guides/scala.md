# Scala Setup Guide

Serena serves Scala through Metals, bootstrapped automatically with Coursier.
The project must be importable by a build server (BSP) — usually Bloop or sbt's
built-in BSP — so Metals can compile and index it.

## Prerequisites

On `PATH`: a JDK (17 or 21 LTS recommended), `sbt`, and the Coursier launcher
(`cs`, or legacy `coursier`; Serena installs `cs` if only `coursier` exists).

## Build import

On first start Metals asks whether to import the workspace. Serena answers three
prompts for it — "Import build", "Import changes", "Connect" — so the build is
imported (for sbt by running `sbt bloopInstall`), `.bloop/` and `.metals/` are
created, and cross-file navigation works. The first run takes as long as the
build needs to load. Set `auto_import_build: false` to decline and import the
build yourself. Any other prompt is dismissed and logged, including "Multiple
build definitions found"; a workspace with more than one build kind still needs
a manual import.

Manual routes:

- **VS Code**: accept "Import build" in the Metals prompt, wait for the import
  and indexing, run "Connect to build server" (`build.connect`), then start
  Serena.
- **Without VS Code** (sbt + Bloop): add `sbt-bloop` to `project/plugins.sbt`,
  run `sbt -Dbloop.export-jar-classifiers=sources bloopInstall`, then
  `sbt compile`, then start Serena.

Without an imported and compiled build, navigation and references may stay
incomplete until the first successful compile. Serena detects `*.scala` and
`*.sbt` files and starts one Metals process per project.

## Monorepos

Metals needs build roots, not the repository root. If the root is not itself a
build root (no `build.sbt`, `build.mill`, `pom.xml`, `.bsp/`, …), Serena scans
up to three levels below and starts one Metals service per build. Override:

```yaml
ls_specific_settings:
  scala:
    project_roots: ["backend", "tooling/plugin"]  # relative to the repository root
    project_root_scan_depth: 3                    # only when project_roots is unset
```

## Waiting for Metals

References come from SemanticDB, which the build server writes as it compiles.
Serena waits for the import, index, and compile before the first cross-file
query of a session; that query takes as long as the project compiles. Tune the
bound when the default is wrong for a large build:

```yaml
ls_specific_settings:
  scala:
    indexing_timeout: 180    # seconds to wait before answering anyway
    indexing_start_grace: 15 # seconds to wait for Metals to report anything
    indexing_quiet_period: 3 # seconds of silence that count as finished
```

## Multiple Metals instances

Running alongside VS Code Metals is supported: H2 AUTO_SERVER makes the first
instance the TCP server and later ones clients, and all share one Bloop process
(port 8212) and its compilation results. Serena leaves Bloop running on stop;
enable `terminate_bloop_on_stop` to stop it. A crash can leave
`.metals/metals.mv.db.lock.db`; `on_stale_lock` defaults to `auto-clean` (other
modes: `warn`, `fail`), and `log_multi_instance_notice` logs a notice when
another Metals is detected.

## OSP use

Do not read a slow or timed-out first query as "no references"; wait, or fall
back to file reads + grep. Build import, Metals bootstrap, and Bloop state are
environment concerns, never work-item work.

## Source

Official Scala setup guide, consulted 2026-12-11:
<https://oraios.github.io/serena/03-special-guides/scala_setup_guide_for_serena.html>.
