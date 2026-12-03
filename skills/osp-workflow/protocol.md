# OSP Workflow Protocol

Shared contracts for every OSP route. Route files define the stages; this file
defines the gates and the artifacts they touch.

## Document tiers (Feature)

| Tier | Durable artifact | Living project docs | Session mirror |
|---|---|---|---|
| T-small | `docs/specs/<date>-<slug>.md` (canonical Spec template, aim <= 400 words) | Change only when a real decision is made -> ADR | `.osp/plan.md` mirrors the `- [ ]` criteria |
| T-medium | `docs/specs/<date>-<slug>.md` | Update the project-level PRD `features.md` and TRD `architecture.md` / `conventions.md` | Mirror |
| T-large | Parent Spec + child Specs + ADR(s) | Update the project-level PRD and TRD; add ADRs | Mirror |

- Product and technical design documents are **project-level living documents**;
  never create per-feature copies.
- Document formats and authoring procedures belong to the separate document
  skill. This route only names artifacts and minimum contracts.
- If a project has no PRD/TRD, create the canonical baseline once (six PRD files
  + three TRD files) through the document skill; do not invent a lightweight
  variant.
- Bug / Experiment T-small document policy belongs to their routes; this table
  is Feature-specific.

## Review matrix (Feature)

| Tier | Default | Mandatory review | If review is skipped |
|---|---|---|---|
| T-small | No review | Client request | AM signs the evidence gate (reversible only) |
| T-medium | AM judgment | Code crosses >1 module or changes a public interface | AM signs (reversible only) |
| T-large | Review | Every child delivery + every ADR/TRD | Never skipped |

- The client may request a review at any time; the AM dispatches the reviewer
  and records the verdict.
- Reviewer scope: code and documents, with mandatory attention to **module
  coupling** and **data pipelines**. The reviewer does not edit code; findings
  return to the producing role, then are re-checked.
- The verdict lives in the Spec's `## Review` section and the reviewer's
  worklog. A separate report is created only when findings exceed five or
  include a high-severity issue.
- The AM's evidence sign-off is the Feature-route amendment to TRD 02; one-way
  doors and T-large never skip review.

## Commit request

Every commit goes through `.osp/commit-request.json`:

```json
{
  "role": "engineer",
  "item": "K43",
  "session": "docs/specs/<file>.md",
  "message": "feat: ...",
  "files": ["exact/path"],
  "evidence": "command -> result",
  "status": "approved"
}
```

- The producing role writes the request; the AM reviews scope, files, evidence,
  and item state, then sets `status: approved`.
- The producing role stages exactly `files` and commits. In L0 sub-agent
  transport the AM executes the commit; the request role and worklog attribution
  do not change.
- A refusal is expected behavior; never use `--no-verify`.

## Worklog and docs index

- Worklog: `.osp/roles/<id>/worklog.jsonl`, append-only. Fields: `date`,
  `item`, `summary`, `files`, `commit_hash`, `session`, `session_ref`,
  `evidence`, `decision`.
- Each stage produces an artifact commit and a worklog commit. The worklog
  commit's evidence cites the artifact commit hash. Worklog commits may be
  batched at a checkpoint, never later than close.
- Docs index: `.osp/docs/index.jsonl` is derived. Append a
  `created|updated|accepted|superseded` event after a document commit and
  rebuild/check with `python scripts/osp_docs_index.py`.

## AM-owned state commits

- The AM writes kanban and parent-Spec child-index changes as a request with
  `role: am`.
- The AM approves its own process commit; the request must contain no source or
  document content.
- Source and document content commits require a non-AM producing role.
- One writer per file; the AM holds the kanban/inbox lock.

## Branch model

- One parent Feature has one branch (`feat/K<n>-<slug>`); child Feature Ks commit
  sequentially on that branch; the parent merges once at close.
- Do not open a branch per child; that produces N merge gates for one
  requirement.
- Two writers must not touch the same file on the branch at the same time.

## Stage handoff

- The AM's `@` message plus the primary-document path, the stage checklist, and
  the next role's task brief is the handoff.
- No separate handoff file; the primary document and worklog are the truth.
- A fresh role session must be able to continue from the primary document, the
  worklog, and the AM message without reading old chat.

## Merge and accept

- The AM's first pass covers scope, files, evidence, conflicts, and tests. It
  decides "ready for the client", not a deep code review.
- One merge+accept ticket; the client approves both in one checkpoint; the AM
  merges the parent branch; writeback and close follow.
- T-small may batch framing into the same checkpoint. T-medium/T-large keep
  framing separate.
- Never auto-merge; silence blocks.

## Size history and route switching

- Re-grade only at: intake, after product definition, after architecture design,
  at child decomposition.
- Any role may raise a size signal; the AM re-grades with
  `../osp-triage/triage.md` and
  records `size_history` in the primary document front-matter and the worklog.
- Upgrade preserves committed artifacts and switches at the next stage boundary.
  T-small -> T-medium adds the missing living-doc/Spec work; T-medium -> T-large
  stops before implementation and enters the architecture lane on the same work
  item.
- Downgrade is allowed only before architecture design starts.
- A child Feature cannot be T-large; re-decompose the parent instead.

## Done gate and parent

- Type-aware: a Feature checks its Spec criteria; an Architecture/Algorithm row
  checks its accepted document; legacy keeps the old rule.
- Parent done = all children done + parent Spec's integration criteria checked +
  living PRD/TRD/ADR updated + docs index rebuilt + client integrated acceptance
  + writeback.
- The AM moves the row to `done` only after the gate passes; never hand-edit the
  board.

## Generic gate sequence (types without a route file)

`intake -> framing -> specify -> dispatch -> execute (TDD) -> review -> merge ->
accept -> writeback -> close`, with the primary document and specialist from
`osp-triage`. This keeps Bug / Experiment / Architecture / Algorithm working
until their route files land.
