---
name: osp-wizard
description: '[Process & team] Generate an interactive wizard for human-only steps such as credentials, CI, or migrations.'
---

# OSP Wizard

Generate an interactive wizard for human-only steps such as credentials, CI, or migrations.

## Trigger

- Generate an interactive wizard for human-only steps such as credentials, CI, or migrations.
- A human must open a dashboard, create a credential, set a CI secret, run a one-off migration, or perform an irreversible cutover.
- Not for steps the agent can perform itself.

## Procedure

1. **What a wizard is.** A **wizard** is a bash script that walks a human, step by step, through a manual procedure that is tedious to do by hand and tedious to re-explain to an AI every time. It opens each URL, says exactly what to click and copy, captures the values, writes them where they belong (`.env`, GitHub secrets), confirms at every stage, and shows how many stages are left.
2. **Use the template, not its library.** The template already solves the UX: stage-by-stage progress, confirmation gates, cross-platform URL opening, hidden secret entry, idempotent `.env` upserts, `gh secret`/`gh variable` writes, and a closing summary. Your job is only to scope the procedure and author its stages; never hand-edit the library above the `STAGES` marker.
3. **Ephemeral by default.** A wizard is ephemeral by default: built for one run, saved to a scratch or `scripts/` path, deleted when the job is done. Commit it only when the client wants a repeatable setup path that should live in the repo.
4. **Scope the procedure.** Read the repo first; do not ask cold:
   - For setup: `.env`, `.env.example`, `.env.*`, `README`, `docker-compose*`, framework config, and `.github/workflows/*` (every `secrets.*` / `vars.*` reference is a value the wizard must produce).
   - For a migration or transition: the current state, the target state, and the irreversible actions between them.
   Show the ordered stages and the values each produces; let the client add, drop, or reorder. Done when every stage is named and, for each captured value, you know where the human gets it, where it is written, and whether it is secret.
5. **Map each stage's journey.** For each stage, write the precise path a human follows: which URL, what to do, where the value is shown, which variable it fills. Never invent a UI or a command; ask the client or check the docs.
6. **Author the wizard.** Copy `template.sh` to the target path. Replace the example stage with one `stage` per step in dependency order. Use `stage`, `say`/`step`, `open_url`, `ask`/`ask_secret`, `write_env`, `set_secret`/`set_var`, `pause`/`confirm`. Set `TOTAL_STAGES`. Open the URL before asking for its value; use `ask_secret` for secrets; `write_env` every persisted value; `set_secret` only what CI needs; `confirm` before an irreversible action. Keep a stage to one focused task.
7. **Verify and hand off.** `bash -n <script>`; run `shellcheck` if available. `chmod +x <script>`. Do not run it end-to-end; trace it statically: every value from the scope step is captured and lands where it should, and every `set_secret` name matches a `secrets.*` reference in CI. Tell the client how to run it. If it is a repeatable setup path, commit it and link it from the README.
8. **OSP output.** `scripts/<name>.sh` when committed; otherwise a scratch path outside the repo. No new durable document.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Done evidence: the stage list and the captured values are confirmed; every value is captured, written, and (when secret) hidden.
- The script passes `bash -n` and `shellcheck` when available; the static trace covers every scoped value and every `set_secret` name matching a `secrets.*` reference in CI.
- The run instructions and the ephemeral/committed status are recorded; evidence is the stage list, the script path, the static trace, and the run command.

## Stop

- Not for steps the agent can perform itself; never invent a UI, command, or value source.
- Never hand-edit the library above the `STAGES` marker; do not run the wizard end-to-end.
- No new durable document; commit only a repeatable setup path the client wants to keep.
- Never self-accept.
