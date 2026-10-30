<!--
Template: Spec | Word budget: aim <= 400 words.
Naming: docs/specs/<yyyy-mm-dd>-<title>.md.
Evidence-gate contract: the ACTIVE spec's acceptance criteria are the durable source of truth;
.osp/plan.md mirrors or cites them while the task runs (the Stop hook reads .osp/plan.md only).
-->

# Spec: install surface and agent plugin

- Date: 2026-10-30
- Status: satisfied
- traces_to: none — internal installer/CLI change (T-medium)
- Tech refs: docs/README.md (install contract), ADR 2026-10-30-install-surface-and-agent-plugin

## Background

`osp install` currently copies `roles/`, a thin `scripts/`, and `.trae/{rules,skills,templates}`
into every project while the same payload already exists at user level, leaving the
project cluttered and letting hooks die silently on a cwd change. This spec pins the
slimmed install surface, the runtime-owned `osp hook` verb, and the user-level agent
plugin install at 0.1.3.

## Acceptance criteria

- [x] C1 `osp hook` lives in the runtime (`server/hooks.py`) and dispatches
      SessionStart / PreToolUse / PostToolUse / Stop with the current semantics;
      invalid input exits 0 and appends `.osp/hook-errors.log`; the project-level
      `scripts/osp_hook.py` still works as a thin shim. Evidence: hook pytest suite
      plus a manual `echo '{"hook_event_name":"SessionStart"}' | osp hook`.
- [x] C2 A wired project contains only `.trae/hooks.json`, `.osp/config.json`,
      `.osp/install.json`, and the marked `.gitignore` block; no `roles/`, no
      `scripts/`, no `.trae/{commands,skills,rules,templates}`. Evidence: installer
      test asserting the created tree.
- [x] C3 `.trae/hooks.json` carries the literal `osp hook` command for every OSP
      event, preserves user entries, and is not written with `--no-hooks`. Evidence:
      installer test reading the merged file.
- [x] C4 Post-deploy verification runs the exact `osp hook` command from a temp cwd
      with a SessionStart payload; pass requires exit 0 and `[OSP]` output; when
      `osp` does not resolve, install fails loudly with restart/PATH guidance and
      never reports success. Evidence: one passing and one failing test.
- [x] C5 `osp install --agent trae` installs the user-level plugin at
      `<agent-home>/old-school-programming/0.1.3` with both manifests at 0.1.3 and
      `.success`; an unknown agent exits 2 and lists available agents;
      `--no-agent-plugin` skips the install; `--agent-home` overrides the root.
      Evidence: CLI/installer tests against a tmp agent home.
- [x] C6 Reinstall removes legacy OSP-managed files listed in the old
      `.osp/install.json` (`.trae/{commands,skills,rules,templates}`,
      `scripts/{osp_hook.py,roleloader.mjs}`) and old same-name plugin version
      directories; `roles/` is kept and reported. Evidence: test seeded with a
      legacy tree.
- [x] C7 Role indexing falls back to the runtime `roles/` directory when a project
      has none, and project `roles/` overrides built-ins by id when present; work
      logs stay at `.osp/roles/<id>/worklog.jsonl`. Evidence: pytest.
- [x] C8 Version 0.1.3 is unified across `pyproject.toml`, `server/app.py`,
      plugin manifests, and `runtime.json` written by install. Evidence: grep plus
      `uv run pytest -q` and `node --test` green.

## Write-back check

After all criteria pass, close the loop before declaring done:

- [x] New architectural decision made? → the ADR is written with this spec.
- [x] Conventions or architecture changed? → update `docs/README.md`.
- [x] Project structure changed? → refresh the digest: `python scripts/osp_init.py`
