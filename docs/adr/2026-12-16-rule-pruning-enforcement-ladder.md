---
id: adr-2026-12-16-rule-pruning-enforcement-ladder
type: adr
work_item: K138
status: accepted
supersedes: null
owner: am
created: 2026-12-16
---

# ADR: Prune prose rules along the enforcement ladder

- Date: 2026-12-16
- Status: accepted

## Context

The skill/role surface accumulated prose rules faster than enforcement. An
audit (2026-12-16, this session) found three classes, judged by the "correct"
philosophy: enforcement ladder architecture > types > lint/gates > tests >
docs; every new check must fail on a real historical error; rules pair with
enforcers; an error class needs at least two occurrences to justify a
standing rule.

- (a) Rules without enforcement: `check_commit_message` in
  `scripts/osp_commit_gate.py` is an empty reserved interface (deferred by
  the K77-era ADR); the ≤2-dispatch handoff budget
  (`skills/osp-workflow/dispatch.md`) has no script enforcement; several
  role files repeat owner contracts in full (pm placement/budget, am
  silence rule, delivery-git worklog timing).
- (b) Structurally dead rules: `skills/osp-wizard/` is an empty shell (its
  `template.sh` never existed); `--include-frozen-db` prose survives the K81
  removal; README still calls `.osp/roles.db` "frozen legacy"; ~20 pointers
  name retired skills (`/osp-merge`, `osp-implement-spec`, `osp-prototype`,
  `osp-domain-modeling`, `/osp-help`).
- (c) Single-incident rules: pm K94/K95 wording parenthetical; am
  "or a C: path" (K89 residue, contradicts the K94 meta-rule); the
  `new-child`/`new-top-level` selector ban (K90 only).

Real historical commit-message violations exist: `257f98a`, `14a466a` and
siblings use `role: am — ...` (type outside the allowed set, header > 72
chars).

## Decision

Prune all three classes in K138. Implement `check_commit_message` strictly
(Conventional Commits only); AM state commits move from `role: am — ...` to
`chore(state): ...`. Keep the handoff budget advisory and deduplicate its
prose to the single owner. Delete the K90 selector ban: the client accepted
Orca's worktree mechanism and moved its default workspace to D:, so the
incident no longer justifies a standing rule.

## Plain-language summary (mandatory, ≤ 150 words)

OSP had many written rules that nothing checked, plus leftovers from deleted
features and one-off accidents. We delete the dead ones, move the
commit-message rule into the commit gate so bad messages are refused
automatically (with tests built from real past mistakes), and keep only one
full copy of each shared rule — other files keep a one-line pointer. The
"at most two dispatches per stage" budget stays advice, not a hard block,
because tracking stages in code costs more than it saves. One old ban on
Orca worktree selectors is dropped because you accepted Orca's worktree
behavior and moved its default workspace to D:. Cost: AM state commits
change shape to `chore(state): ...`; history keeps the old shape.

## Alternatives considered

- Keep `role: am` as a sanctioned exception in the checker — why not chosen:
  dual-track convention; the client chose strict unification.
- Enforce the dispatch budget in `osp_events.py worker-start` — why not
  chosen: requires a stage field in worklog/events; cost exceeds benefit.
- Compress the selector ban to a one-line API fact — why not chosen: the
  client ruled the K90 incident ignorable after accepting Orca's mechanism.

## Consequences

- Positive: one owner per rule; the commit convention becomes machine-checked
  with regression tests on real historical errors; dead pointers stop
  misleading routing.
- Negative / costs: AM state-commit format changes; ~20 pointer edits touch
  many files; the deleted selector ban leaves no signpost if Orca semantics
  change again.
- Follow-ups: none beyond K138; a second selector incident would re-open the
  rule under the two-occurrence criterion.