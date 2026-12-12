# Plan: Role lifecycle — new roles, display renames, work-log inheritance

- Date: 2026-11-03
- Status: completed
- Related: Spec docs/specs/2026-11-03-role-lifecycle.md; ADR docs/adr/2026-11-03-role-identity-and-rename.md; phase-2 design docs/plans/2026-11-03-role-id-migration.md

## Goal

Record and prove the role-lifecycle policy: ids are immutable, display fields can be renamed in place, work logs follow the id and render the current name, new roles start with zero logs, and id migration is a separate future tool.

## Scope

- In: an accepted ADR, lifecycle sections in two skills plus README/docs/README/TRD/PRD, one pytest file, a proposed phase-2 id-migration design.
- Out: migration code, schema changes, console editing, aliases, name snapshots, role merging.

## Steps

1. **Spec and board:** create this Plan and the Spec; add a kanban row with the Spec path and move it to `doing`; rewrite `.osp/plan.md`.
2. **Decision:** write the ADR with the immutable-id policy, the display-rename procedure, the log-inheritance rule, the delete-is-not-rename warning, and the deferred id migration.
3. **Phase-2 design:** write `docs/plans/2026-11-03-role-id-migration.md` — CLI/API, filesystem moves, SQLite transaction, JSONL, runs/requests, multi-project, rollback, dry-run, tests.
4. **Docs:** add the lifecycle section to `skills/roleloader` and `skills/osp-customize`; add concise sections to README/docs/README; update TRD conventions/boundaries and PRD F1.
5. **Characterization test:** `tests/test_role_lifecycle.py` — display rename keeps logs and current name; new role syncs with empty logs; removed package goes inactive while logs remain.
6. **Verify:** run `uv run pytest`, `node --test`; report real counts and any failures honestly.
7. **Write-back:** check the Spec/plan criteria, `python scripts/osp_init.py`, move the kanban row to done, commit by module.

## Evidence expectations

- The test output names the three lifecycle cases and their assertions.
- The ADR and phase-2 design are readable without the conversation.
- Both command forms are present: `osp sync` / `osp load` / `osp new` and `node scripts/roleloader.mjs ...`.

## Evidence

- `uv run pytest -q`: 252 passed, 1 warning.
- `node --test`: 51 passed (run in dev-mode with `.osp/config.json` temporarily set aside because the installed runtime's port otherwise overrides the test's `OSP_ROLE_PORT`; the config was restored).
- `tests/test_role_lifecycle.py`: 2 passed — display rename keeps the work log and shows the current name; a new role starts with zero logs; removing the package marks it inactive while the old id keeps the log.
- ADR and phase-2 design written; docs updated; kanban K26 done through the gate; `osp_init` refreshed.

## Risks

- The test might accidentally depend on the real `roles/` or `.osp/roles.db`; it must use a temp roles dir, temp DB, and temp root.
- `sync` deactivates missing packages; the test must prove logs survive deactivation without asserting an unsupported id rename.
- Documentation must not imply that changing `[role].id` is safe; the ADR says it is forbidden.
