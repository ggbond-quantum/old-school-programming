# ADR: Remove the OSP console

- Date: 2026-12-01
- Status: accepted; the API-only server it kept was later removed by [2026-12-01-remove-runtime-cli](2026-12-01-remove-runtime-cli.md)
- Narrows: [2026-12-01 OSP scope after Orca](2026-12-01-osp-scope-after-orca.md) item 6

## Context

The TypeScript console (M2) was built to browse role profiles, work logs, the
constellation, and module snapshots. After the Orca scope decision and the
TopoCodology split, its remaining views are Roles and Work logs. Both already
have durable, scriptable surfaces: role packages are files, `roleloader
list/load` renders activation bundles, work logs are written through
`roleloader log` and read through `GET /api/worklogs`.

Maintaining a separate `tsc` app, a build step, static serving, installer
payload entries, and console-specific tests now costs more than the UI
provides. Orca and other hosts can present the same data, and a read-only web
page is not where the governance value lives.

The author decided on 2026-12-01 that OSP no longer ships the console. OSP keeps
roles, the other skills, work logs, the commit/evidence gates, and the document
pipeline.

## Decision

1. **Delete the console application.** Remove `console/` source, build scripts,
   package manifests, compiled `dist/`, and its tests. OSP has no TypeScript
   UI.
2. **Keep the HTTP API.** The role server still serves roles, activation, work
   logs, commit requests, and project/health routes on `127.0.0.1:6677`. The
   server no longer mounts static files; `GET /` returns 404.
3. **Keep the CLI and ledger.** `roleloader` / `osp` remain the supported human
   interface for roles, work logs, the gate, and the board. `GET /api/worklogs`
   remains the machine interface.
4. **Shrink the installer.** `console/dist` is removed from the runtime copy,
   installer payload, and setup assets. Installation keeps server, skills,
   roles, rules, templates, scripts, and the CLI.
5. **No replacement UI in this decision.** An Orca panel or a separate UI
   project is a future consumer, not part of OSP.

## Alternatives considered

- **Keep the read-only console** — rejected: two views, a build toolchain, and
  static serving for data already available through the CLI/API.
- **Move the console to a separate project** — deferred: no user has asked for
  a standalone UI; a separate project would still need the same API.
- **Replace it with an Orca panel now** — deferred: Orca owns execution and
  presentation; OSP should finish the smaller governance surface first.

## Consequences

- Positive: one less build toolchain and static surface; the installer shrinks;
  no Node dependency for console builds; the governance boundary stays clear.
- Negative / costs: no browser view of roles or work logs; users rely on
  `roleloader list/load`, `osp log`, the API, or Orca. Existing bookmarks to
  `http://127.0.0.1:6677/` return 404.
- Follow-ups: reinstall the local runtime after rebuilding; update the plugin
  payload; consider an Orca evidence panel later. Historical console specs and
  plans remain as record.
