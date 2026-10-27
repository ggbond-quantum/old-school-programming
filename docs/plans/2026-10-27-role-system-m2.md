# Plan: Role system M2 — TypeScript console

- Date: 2026-10-27
- Status: completed
- Related: Spec docs/specs/2026-10-27-role-system-m2.md; PRD docs/prd/2026-10-27-role-management-system/; TRD docs/trd/2026-10-27-role-management-system/; ADR docs/adr/2026-10-27-role-system-database-and-server.md

## Goal

Ship a read-only console served by the role server: role profiles, work-log list, constellation, and module graph — built by `tsc` into plain ES modules with no framework and no bundler.

## Scope

- In: `console/` (package.json, tsconfig, build script, `src/*.ts`, `index.html`, `styles.css`), static mount in `server/app.py`, a static-mount test, a node test for pure graph/layout helpers, README/TRD updates.
- Out: workflow dispatch (M3), Docker, editing data from the console.

## Steps (small, runnable, verified)

1. **Pre-register:** create this Plan and the M2 Spec; set kanban K4 to `doing` with the Spec path; rewrite `.osp/plan.md` with the M2 criteria.
2. **Scaffold:** add `console/package.json`, `tsconfig.json`, `build.mjs`, `index.html`, and `src/styles.css`; install TypeScript locally. Evidence: `npm run build` emits `dist/index.html`, `dist/styles.css`, `dist/app.js`.
3. **Static mount:** write a failing pytest that serves a temporary `console/dist`; add the mount to `server/app.py`. Evidence: pytest green.
4. **Shell + roles:** API client and types, top navigation, role card grid and detail panel fed by `/api/roles` and `/api/roles/{id}/activation`. Evidence: browser shows 10 cards and a detail panel.
5. **Work-log list:** newest-first table, role filter, text search, empty state. Evidence: browser list matches seeded logs.
6. **Constellation:** pure graph builder (role/file/date links) and force layout; canvas renderer with pan, zoom, hover, click focus. Evidence: node/link render from seeded logs.
7. **Modules:** community hulls, purpose labels, directed edges, isolated list, search, hover, refresh. Evidence: rendered real snapshot and a second refresh.
8. **Verification:** rebuild; seed work logs; browser smoke over all views; save screenshots; run pytest and node tests.
9. **Write-back:** README/TRD/plan/kanban sync, `osp_init.py`, check every criterion, commit by module (console, server, docs).

## Three essentials per step

Each step reports: (1) what the step does, (2) what the new code does, (3) what a successful run shows.

## Evidence

- `npm run build` → `console built: dist/index.html, dist/styles.css, dist/main.js`.
- pytest 33 passed; node tests 10 passed (4 console graph/layout + 6 roleloader).
- Headless Edge on `127.0.0.1:6677`: 10 role cards, 16 seeded log rows, constellation canvas 69,870 painted pixels, module canvas 129,087 painted pixels, snapshot 27 modules / 21 edges / 6 isolated; screenshots under `.screenshots/m2-*.png`.
- Port note: Chromium blocks 6666 as an IRC unsafe port, so the default moved to 6677 (`OSP_ROLE_PORT` overrides).

## Risks

- Canvas math can produce unstable layouts → deterministic seeded initial positions; no random source at runtime.
- Large graphs can stall the frame → cap rendered labels, O(n²) repulsion is acceptable up to the 200-log fetch limit.
- Serving `dist` couples the API to a build → the mount is conditional; tests use a temporary dist, so the API suite stays independent.
- Browser verification needs a live server → start, seed, verify, and stop within one managed run; screenshots are evidence, not source.
