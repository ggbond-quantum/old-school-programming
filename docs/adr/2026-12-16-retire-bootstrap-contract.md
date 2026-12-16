---
id: adr-2026-12-16-retire-bootstrap-contract
type: adr
work_item: K141
status: accepted
supersedes: null
owner: client
created: 2026-12-16
---

# ADR: Retire the bootstrap contract mechanism

## Plain language summary

The bootstrap contract was a separate setup checklist: a recipe in the
`osp-init` skill called `scripts/osp_bootstrap.py` to scan a repository for
install and verify commands, write them to `.osp/bootstrap/contract.md`, and
run a repair loop. It duplicated what the normal project init and repository
docs already cover and added another state directory, script, eval suite, and
doc section to maintain. This decision removes the whole mechanism: the recipe
file, the script, its eval cases, its docs and SAD entries, its tests, and the
`.osp/bootstrap/` ignore lines. The standard `/osp-init` flow remains the way
to initialize a project.

## Context

The client reviewed `skills/osp-init/references/bootstrap.md` and judged it
redundant. The mechanism had its own skill recipe, `scripts/osp_bootstrap.py`,
a `BSP-*` eval suite in `evals/run_evals.py`, a docs section, SAD deployment
and building-block entries, and a gitignored `.osp/bootstrap/` state directory
(created by the script and provisioned in `.gitignore` by `osp-init`). None of
it was required by a gate, route, or other skill; `/osp-init` already creates
and refreshes the `.osp/` state, and repository setup guidance lives in the
repository's own docs.

## Decision

1. Delete `skills/osp-init/references/bootstrap.md` and remove the bootstrap
   recipe from `skills/osp-init/SKILL.md` (description, trigger, and Recipes
   row).
2. Delete `scripts/osp_bootstrap.py` and the `BSP-*` eval suite
   (`BOOT_CASES`, `run_boot_case`, and the `BOOT` path) from
   `evals/run_evals.py`; drop the `BOOT_CASES` patch from its test.
3. Remove the active documentation of the mechanism: the `docs/README.md`
   Bootstrap contract section, the `osp_bootstrap.py` building-block row, the
   project-bootstrap deployment step, the repository layout line, the package
   README mention, and the `.osp/bootstrap/` ignore lines in `.gitignore` and
   `osp_init.py`.
4. Update the tests that pinned the recipe, its description triggers, and the
   lazy `.osp/bootstrap/` directory check. Historical records (plans, Specs,
   accepted ADRs, kanban rows) stay untouched.

## Alternatives

- **Keep the script but delete only the skill recipe**: rejected; the script,
  evals, docs, and gitignore entry would remain as an unreachable duplicate of
  normal init.
- **Keep the mechanism and shorten the recipe**: rejected; the client judged
  the whole mechanism redundant, not just the wording.

## Consequences

- `osp-init` has two recipes left (`customize`, `project-context`) and no
  bootstrap mode; `scripts/` ships no bootstrap script.
- `.osp/bootstrap/` is no longer provisioned or ignored; no active guide or
  eval refers to a bootstrap contract.
- Repository setup and verification are handled by the normal `/osp-init`
  flow and the repository's own docs.
