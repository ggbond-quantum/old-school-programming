---
id: adr-2026-12-03-review-pr-commit-conventions
type: adr
work_item: K52
status: accepted
supersedes: null
owner: am
created: 2026-12-03
---

# ADR: Review Stage, Stage PRs, and Commit Conventions

- Date: 2026-12-03
- Status: accepted
- Deciders: client, AM
- Related: [Five workflow split](2026-12-03-five-workflow-split.md), `skills/osp-code-review/`, `skills/osp-merge/`, `skills/osp-workflow/protocol.md`

## Context

The review stage, the merge/accept/writeback gates, and the git commit surface
are only partly codified. `osp-code-review` already verifies findings and writes
them back, but it has no explicit Standards/Structure lenses and no four-level
severity matrix. `osp-merge` does an AM first pass on the branch, but there is
no stage-level PR that the AM reviews. Commit messages follow Conventional
Commits in practice, but the rule is not written down and the commit gate does
not check the message.

The client wants every stage's commits to form a PR delivered to the AM. The AM
does an initial review and decides whether the item needs a human decision. The
AM therefore reviews both the PR and the branch merge.

## Decision

1. **Review skills.** `osp-code-review` remains the reviewer tool. It adds
   **Standards** and **Structure** lenses, a quick/thorough depth, a four-level
   severity matrix, and a timing contract. A new `osp-receive-review` skill
   carries the producer's response protocol. No `osp-review` orchestrator is
   added.
2. **Review scope.** Lenses: Blind, Edge, Verification, Acceptance, Standards
   (repo conventions + Fowler smell baseline), Structure (module dependencies,
   data flow, layer boundaries, public interfaces). Thorough runs all; quick
   runs Blind + Acceptance (+ Spec when present).
3. **Review timing.** Quick in-loop review after each green slice is optional
   and non-blocking. A thorough gate review is mandatory after all implementation
   and tests are green, before merge. ADR/TRD is reviewed before the decision.
   T-large child and integrated review details are owned by a separate session.
4. **Severity.** Four levels plus verification conclusions:
   - **Blocker** — correctness, security, data loss, public-interface break,
     missing verification, one-way-door violation; blocks merge and acceptance.
   - **High** — module boundary/coupling violation, data-flow error, missing
     required Spec behavior, critical test gap; blocks acceptance.
   - **Medium** — maintainability, edge case, performance risk, convention
     violation; fix or defer with an owner.
   - **Low** — naming, style, minor duplication, optional improvement; record or
     defer.
   - `false` / `maybe-false` are verification conclusions, not severities.
5. **Response.** The producer reads, restates, verifies at `file:line`,
   evaluates, and responds technically (no performative agreement). Fix order:
   Blocker/High, then simple, then complex; one item at a time with tests.
   Decision-needed goes to the client; deferred goes to the board/Spec; the
   reviewer re-checks. The reviewer does not edit code.
6. **Stage PR.** A working branch is created from `main` or `master`. One PR
   per parent `K<n>` is opened from the working branch to the base branch; each
   stage's commits update that PR and trigger a stage review request to the AM.
   L0 uses a local PR package (branch + base/head + PR body + AM review
   request); L1/remote uses a real PR under the same contract. The final merge
   remains one merge per parent.
7. **AM review.** The AM first-pass covers scope, files, evidence, risk, and
   one-way doors. If no human decision is needed, the AM approves and the stage
   continues; otherwise the AM opens a decision ticket. The merge gate is a
   separate integration check; the AM reviews both the PR and the branch merge.
   The client sees escalated decisions and final acceptance only.
8. **PR body.** Use the matt template: Summary (diagram/diff/tree), Evidence
   (before/after), Merge Danger (door + blast radius), plus Spec/ADR links, the
   commit list, and the review verdict. The title follows Conventional Commits.
9. **Commit messages.** Conventional Commits in English:
   `type(scope): subject`, imperative, <=72 characters, no period; types
   feat/fix/refactor/docs/test/chore/perf/build/ci; body explains what/why;
   footer `Refs: K<n>`; one-way doors add `BREAKING CHANGE:`; no emoji or AI
   attribution; one module per commit.
10. **Commit gate interface.** `osp_commit_gate` gets a
    `check_commit_message(message)` interface that currently returns no
    findings. Message enforcement is deferred until the hook work is revisited;
    this ADR records the deferral so it is not forgotten.
11. **Merge/accept/writeback.** Review gate -> merge+accept ticket -> merge ->
    writeback -> close. Merge requires no open Blocker/High, green tests, Spec
    evidence, a passing merge gate, and an approved ticket. Acceptance is the
    client's confirmation of the Spec and integrated behavior. Writeback:
    decisions -> ADR, conventions/architecture -> TRD, structure -> `/osp-init`,
    docs index, worklog. Close only after both gates and writeback, with no open
    High/Medium.

## Consequences

Positive:

- Review scope, timing, severity, and response are explicit and testable.
- Stage-level PRs give the AM a reviewable delta without multiple merges.
- Commit messages and PR bodies are consistent and evidence-bearing.
- The commit-gate message interface is reserved without changing behavior.

Negative:

- The PR package adds an artifact per parent item; the AM has one more review.
- Four severity levels require discipline; reviewers must verify before grading.
- PR-based flow needs a remote host in L1; L0 only has the local package.

Risks:

- AM PR review can drift into deep code review; the skill must cap it at scope,
  evidence, risk, and one-way doors.
- A local PR package without a remote can be mistaken for a real PR; the body
  and protocol must state the form.
- T-large review is not covered here; child/integrated review needs the new
  session.

## Alternatives considered

- Keep the current merge gate only: no stage-level PR, but the client asked for
  one.
- One stage branch and PR per stage: more isolation, but N merge gates for one
  requirement.
- Per-commit PR: too granular.
- Commit message lint now: deferred to avoid changing hooks in this change.

## Follow-ups

- T-large review (child integration, parent acceptance, cross-module dependency
  map) in a separate session.
- Implement the `check_commit_message` enforcement in a later hook change.
- Update the AM menu, `osp-help`, `docs/README`, tests, and the plugin payload.
