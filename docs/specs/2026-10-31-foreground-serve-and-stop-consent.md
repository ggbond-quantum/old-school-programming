# Spec: Foreground serve + ask-before-stop

- Date: 2026-10-31
- Status: active
- Size: T-small
- Board: K21

## Background

Sandboxed hosts reclaim a detached server child when the launching command exits, so `roleloader serve` / `osp serve` can report ready and be gone by the next call. The workflow must offer a foreground mode that lives in a persistent terminal, and must ask the user before stopping a shared server.

## Acceptance criteria

- [x] C1 `osp serve --foreground [--data <dir>] [--port N]` runs the server in the foreground: it reuses a healthy instance, registers `--data` as usual, does not detach, prints the ready line plus how to stop, and returns the server's exit code when `osp stop` or Ctrl+C ends it.
- [x] C2 `node scripts/roleloader.mjs serve --foreground` starts the resolved runtime in the foreground (stdio inherited, no detached child), prints the ready line, and returns when the server exits; the no-runtime fast-failure path still exits 1 with the `osp install` / `osp serve --data` guidance.
- [x] C3 Both usages (`osp help` and `roleloader --help`) list `--foreground`.
- [x] C4 `skills/osp-workflow/SKILL.md` step 4 starts the server with `--foreground` in a persistent terminal and documents the reaping fallback; step 12 asks the user whether to stop the server and runs `osp stop` (repo checkout: `node scripts/roleloader.mjs stop`) only on consent, warning that a machine server is shared by every registered project.
- [x] C5 `skills/roleloader/SKILL.md` documents `--foreground` and the ask-before-stop rule.
- [x] C6 Tests: a pytest case proves `osp serve --foreground` uses the non-detached run path; a node test proves `--foreground` is documented and the no-runtime path still fails fast; `node --test` and `uv run pytest -q` are green.

## Write-back check

- [x] No ADR: a small CLI/skill affordance, not an architectural decision.
- [x] No TRD: the server/runtime contract is unchanged.
- [x] No structure change: no new module.
- [x] Close-out: commit the six files, check every criterion, move K21 to done.
