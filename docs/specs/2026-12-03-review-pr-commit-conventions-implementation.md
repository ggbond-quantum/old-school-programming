---
id: spec-2026-12-03-review-pr-commit-conventions-implementation
type: spec
work_item: K52
status: satisfied
supersedes: null
owner: am
created: 2026-12-03
---

# Spec: Review, Stage PR, and Commit Conventions Implementation

- Date: 2026-12-03
- Status: satisfied
- traces_to: [ADR review/PR/commit](../adr/2026-12-03-review-pr-commit-conventions.md)

## Goal

Make the review stage, the stage-level PR, and the git commit surface explicit:
Standards/Structure lenses, quick/thorough timing, a four-level severity matrix,
a producer response protocol, a stage PR package reviewed by the AM, Conventional
Commits, and formal merge/accept/writeback gates.

## Scope

In scope:

- `osp-code-review` enhancement;
- new `osp-receive-review` and `osp-pr` skills;
- `protocol.md` review/PR/commit/merge sections;
- `osp-merge` PR precondition;
- `osp_commit_gate` message-check interface (no enforcement);
- AM menu, `osp-help`, `docs/README`, tests.

Out of scope:

- T-large review details (child integration, parent acceptance, cross-module
  dependency map) — separate session;
- commit message enforcement (interface only);
- changing the local merge or Orca merge internals;
- a real remote PR host implementation.

## File changes

### 1. `skills/osp-code-review/SKILL.md`

- Add **Standards** lens: repo conventions + the Fowler smell baseline; repo
  standard overrides the baseline; smells are judgement calls; skip what tooling
  enforces.
- Add **Structure** lens: module dependencies, cycles, layer violations, public
  interface changes, data flow (source → transform → store/output), ownership,
  validation, error paths, side effects.
- Add **depth**: `quick` (Blind + Acceptance + Spec when present) and `thorough`
  (all lenses). Default: quick in-loop; thorough before merge; thorough is
  mandatory for cross-module, public interface, security, data-loss, or T-large.
- Add **timing**: quick after a green slice (optional, non-blocking); gate
  review after all implementation and tests are green, before merge; ADR/TRD
  review before the decision.
- Add the **four-level severity matrix** (Blocker/High/Medium/Low) and the
  verification conclusions (`false`/`maybe-false`); map to
  decision-needed/patch/defer.
- Add the **response** reference to `osp-receive-review`; the reviewer does not
  edit code.
- Keep the existing verification, Spec `## Review findings`, buckets, and
  writeback.

### 2. `skills/osp-receive-review/SKILL.md` (new)

- Producer protocol: read → restate → verify at `file:line` → evaluate →
  technical response → fix one item at a time with tests.
- No performative agreement; no blind implementation; clarify unclear items
  before fixing anything.
- Fix order: Blocker/High → simple → complex.
- Decision-needed → client; deferred → board/Spec; rejected → recorded reason.
- Push back with technical reasoning; if wrong, state the correction factually.
- Reviewer re-checks; the reviewer never edits code.

### 3. `skills/osp-pr/SKILL.md` (new)

- Working branch is created from `main` or `master`; one PR per parent `K<n>`
  from the working branch to the base branch.
- Each stage's commits update the PR; the AM receives a stage review request
  with the stage delta.
- L0 local PR package: branch, base/head SHA, PR body, AM review request; L1/
  remote: real PR with the same contract.
- PR body: Summary (diagram/diff/tree), Evidence (before/after), Merge Danger
  (door + blast radius), Spec/ADR links, commit list, review verdict.
- Title follows Conventional Commits.
- AM first-pass checklist: scope, files, evidence, risk, one-way door; approve
  and continue, or open a decision ticket; the merge gate remains separate.
- No auto-merge; no push without approval; the client sees escalated decisions
  and final acceptance only.

### 4. `skills/osp-workflow/protocol.md`

- Add `## Review timing and depth`.
- Expand the review matrix with the four-level severity and the response
  reference.
- Add `## Stage PR` with the working-branch/base, one PR per parent, stage
  delta, and AM first-pass rules.
- Add `## Commit messages` with the Conventional Commits rule.
- Add the `osp_commit_gate` message-check interface note and the deferral.
- Formalize `## Merge and accept` and `## Writeback and close`:
  - review gate → merge+accept ticket → merge → writeback → close;
  - merge preconditions: no open Blocker/High, green tests, Spec evidence,
    passing merge gate, approved ticket and PR first pass;
  - acceptance: client confirms Spec and integrated behavior;
  - writeback: decisions → ADR, conventions/architecture → TRD, structure →
    `/osp-init`, docs index, worklog;
  - close only after both gates and writeback, no open High/Medium.

### 5. `skills/osp-merge/SKILL.md`

- Add the PR first-pass as a precondition: the AM has reviewed the PR and
  either approved it or resolved the decision ticket.
- State that the AM reviews both the PR and the branch merge; the merge gate is
  still the integration check.
- Keep local-only merge and no auto-merge.

### 6. `scripts/osp_commit_gate.py`

- Add `check_commit_message(message: str) -> list[str]` that currently returns
  an empty list, with a docstring naming the reserved Conventional Commits
  rules.
- Do not wire it into the pre-commit path yet; the future `commit-msg` hook will
  call it. Record the deferral in the protocol and ADR.
- Add a unit test that the function returns no findings today.

### 7. Menus, help, docs, tests

- `roles/am/role.toml`: add a `PR` menu item for `osp-pr`.
- `roles/engineer/role.toml`: add a `RR` menu item for `osp-receive-review`.
- `skills/osp-help/SKILL.md`: add `osp-receive-review`, `osp-pr`, and the review
  severity note.
- `docs/README.md`: add the review/PR/commit conventions to the skills section.
- `tests/test_osp_routing.py`: add `osp-receive-review` and `osp-pr` to the
  domain-skill list (descriptions need "Not for").
- `tests/test_commit_gate.py` or a new test for `check_commit_message`.

## Acceptance criteria

- [x] `osp-code-review` has Standards and Structure lenses and quick/thorough
      depth.
- [x] The four-level severity matrix and the response reference are explicit.
- [x] `osp-receive-review` exists with the read/verify/respond/fix protocol.
- [x] `osp-pr` exists with the working-branch/base, one-PR-per-parent, stage
      delta, AM first-pass, and PR body rules.
- [x] `protocol.md` has review timing/depth, stage PR, commit messages, and the
      formal merge/accept/writeback sequence.
- [x] `osp-merge` requires the PR first pass as a precondition.
- [x] `osp_commit_gate.check_commit_message` exists as a no-op interface and is
      tested.
- [x] The AM and engineer menus, help, README, and routing test are updated.
- [x] The full suite passes; docs index is current.
- [x] T-large review remains out of scope and is noted.

## Implementation evidence

- Commits: `65e775a` (review lenses + receive-review), `f88a0f7` (stage PR + protocol + merge + commit-gate interface), `508a431` (menus/help/docs/tests).
- Tests: `uv run pytest -q` -> 151 passed.
- Docs index: 102 entries.
- `osp_commit_gate.check_commit_message` is a tested no-op; message enforcement is explicitly deferred to the later hook change.
- T-large review remains out of scope for a separate session.

## Test plan

- `uv run pytest -q tests/test_commit_gate.py tests/test_osp_routing.py tests/test_osp_package.py`
- `uv run pytest -q`
- `python scripts/osp_docs_index.py rebuild && python scripts/osp_docs_index.py check`
- Grep for `osp-code-review`/`osp-pr` menu references and the new severity terms.

## Commit split

1. `docs(adr): define review, stage PR, and commit conventions` (ADR + Spec).
2. `feat(review): add Standards/Structure lenses and the severity matrix`.
3. `feat(review): add the receive-review and PR skills`.
4. `feat(protocol): formalize review, stage PR, commit, merge, and writeback`.
5. `feat(commit-gate): reserve the commit-message check interface`.
6. `docs(spec): record the review/PR/commit evidence`.

## Out of scope

- T-large review details.
- Commit-message enforcement.
- Remote PR host implementation.
- Changes to Orca dispatch/merge internals.
