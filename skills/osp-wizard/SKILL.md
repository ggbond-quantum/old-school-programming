---
name: osp-wizard
description: '[Process & team] Generate an interactive bash wizard that walks a human through steps only they can perform: credentials, CI secrets, third-party dashboards, or a one-off migration. Use when a manual step blocks implementation. Not for steps the agent can perform itself, and not for production code.'
---

# OSP Wizard

## Overview

A **wizard** is a bash script that walks a human, step by step, through a manual
procedure that is tedious to do by hand and tedious to re-explain to an AI every
time. It opens each URL, says exactly what to click and copy, captures the
values, writes them where they belong (`.env`, GitHub secrets), confirms at every
stage, and shows how many stages are left.

The template already solves the UX: stage-by-stage progress, confirmation gates,
cross-platform URL opening, hidden secret entry, idempotent `.env` upserts,
`gh secret`/`gh variable` writes, and a closing summary. Your job is only to
scope the procedure and author its stages; never hand-edit the library above the
`STAGES` marker.

A wizard is ephemeral by default: built for one run, saved to a scratch or
`scripts/` path, deleted when the job is done. Commit it only when the client
wants a repeatable setup path that should live in the repo.

## When / When not

Use when a human must open a dashboard, create a credential, set a CI secret,
run a one-off migration, or perform an irreversible cutover. Do not use for
steps the agent can perform itself.

## Scope the procedure

Read the repo first; do not ask cold:

- For setup: `.env`, `.env.example`, `.env.*`, `README`, `docker-compose*`,
  framework config, and `.github/workflows/*` (every `secrets.*` / `vars.*`
  reference is a value the wizard must produce).
- For a migration or transition: the current state, the target state, and the
  irreversible actions between them.

Show the ordered stages and the values each produces; let the client add, drop,
or reorder. Done when every stage is named and, for each captured value, you
know where the human gets it, where it is written, and whether it is secret.

## Map each stage's journey

For each stage, write the precise path a human follows: which URL, what to do,
where the value is shown, which variable it fills. Never invent a UI or a
command; ask the client or check the docs.

## Author the wizard

Copy `template.sh` to the target path. Replace the example stage with one
`stage` per step in dependency order. Use `stage`, `say`/`step`, `open_url`,
`ask`/`ask_secret`, `write_env`, `set_secret`/`set_var`, `pause`/`confirm`. Set
`TOTAL_STAGES`. Open the URL before asking for its value; use `ask_secret` for
secrets; `write_env` every persisted value; `set_secret` only what CI needs;
`confirm` before an irreversible action. Keep a stage to one focused task.

## Verify and hand off

- `bash -n <script>`; run `shellcheck` if available.
- `chmod +x <script>`.
- Do not run it end-to-end; trace it statically: every value from the scope step
  is captured and lands where it should, and every `set_secret` name matches a
  `secrets.*` reference in CI.
- Tell the client how to run it. If it is a repeatable setup path, commit it and
  link it from the README.

## OSP output

- `scripts/<name>.sh` when committed; otherwise a scratch path outside the repo.
- No new durable document.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.

## Done and evidence

- The stage list and the captured values are confirmed.
- The script passes `bash -n` and `shellcheck` when available.
- Every value is captured, written, and (when secret) hidden.
- The run instructions and the ephemeral/committed status are recorded.
- Evidence: the stage list, the script path, the static trace, and the run
  command.
