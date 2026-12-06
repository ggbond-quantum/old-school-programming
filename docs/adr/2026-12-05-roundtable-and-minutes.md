---
id: adr-2026-12-05-roundtable-and-minutes
type: adr
work_item: K62
status: accepted
supersedes: null
owner: architect
created: 2026-12-05
---

# ADR: Structured roundtable (party mode) triggers and meeting minutes

- Date: 2026-12-05
- Status: accepted

## Context

`skills/osp-party-mode/SKILL.md` already runs a moderated 2–4 role roundtable,
but it only fires when the user explicitly asks, its effectiveness rests on
persona acting alone, and its closing table has nowhere durable to land. Three
gaps surfaced in a grill session:

1. **When to convene.** Nothing tells the AM or a route when a roundtable is
   worth proposing; the room is only ever a user-initiated novelty.
2. **How to keep it honest.** Inline role-play by one mind tends to converge
   too fast (pseudo-consensus), and nothing distinguishes an evidence-backed
   claim from a persona's vibes.
3. **Where conclusions live.** The skill's "never write unasked" rule is right,
   but without a durable record the conclusions die in chat, violating the
   evidence culture (S5, [04 Solution Strategy](../sad/04_solution_strategy.md)).

The external reference is BMAD's `bmad-party-mode` (social persona chat). Its
useful core — distinct voices, real clash, callbacks — is already present; what
OSP needs additionally is a trigger contract and a durable output. Constraints:
the attention protocol ([06 Runtime view](../sad/06_runtime_view.md)) allows
only decision tickets to consume human attention; the decision-brief gate
([ADR 2026-12-03 decision support](2026-12-03-decision-support-and-teaching-layer.md))
owns the client decision surface; ADR 2026-12-03 also pinned "no new artifact
types", which this decision amends in part.

## Decision

1. **Suggestion-tier trigger (must-propose).** A new shared contract
   `skills/osp-workflow/roundtable.md` (beside `protocol.md` and `teaching.md`)
   owns the trigger table. The AM or a route **must propose** convening a
   roundtable when a trigger matches; the user decides whether to convene. A
   roundtable is never a gate, never opens an attention ticket, and never
   blocks. Trigger scenarios: (a) requirement/scope conflict found during
   framing; (b) T-large option comparison at an architecture checkpoint;
   (c) one-way-door stress test before a client decision ticket opens.
   Review pre-flight and non-deterministic bug debates are excluded (review
   flow and Experiment children already own them).
2. **Effectiveness mechanisms in `osp-party-mode`.** (a) Consensus-too-fast
   detection: if the first round raises no opposition, the moderator must
   appoint a devil's advocate and run one more round; the result (including
   "why there was none") is recorded. (b) The independent (separate-agent)
   mode is suggested for the one-way-door stress test. (c) Two-tier evidence
   discipline: during the round, every key claim carries evidence (file:line,
   data, precedent) or is explicitly marked as opinion; at close, only
   evidence-backed decisions enter the closing table, the rest degrade to
   unresolved conflicts.
3. **Meeting minutes as a new durable document type.** `docs/meetings/<date>-<slug>.md`
   with template `templates/process/minutes.md` records: topic, cast, main conflicts
   (with the consensus-check result), evidence-backed conclusions, unresolved
   items, and next action. Front-matter: `type: minutes`, `date`, `work_item`
   (when convened inside a work item). **This amends the "no new artifact
   types" constraint of
   [ADR 2026-12-03 decision support](2026-12-03-decision-support-and-teaching-layer.md)
   in part.**
4. **Write-back flow stays gated.** The moderator drafts the minutes; the user
   approves item by item; the minutes commit. Conclusions enter an ADR only
   through the handoff contract: the AM hands off (message + minutes path +
   checklist) to the owning writer skill (e.g. `osp-architecture-design`). If
   the ADR does not exist yet, the conclusions serve as plain-language brief
   material and are referenced when the ADR is created in the normal decision
   flow. The roundtable itself never holds writer rights over ADR/TRD/Spec.
5. **Naming and openness unchanged.** The skill keeps the id `osp-party-mode`;
   the session stays open-ended ("keep going until the user signals done"),
   with the existing "propose closing when the question is exhausted" rule.

## Plain-language summary (mandatory, ≤ 150 words)

A roundtable is when two to four OSP roles debate one question in persona.
Until now it only happened if you asked, its conclusions evaporated, and one
mind playing all parts could agree with itself too easily. Three changes: the
AM will now *propose* a roundtable at three moments — contradictory
requirements, a big architecture choice, or before an irreversible decision —
and you say yes or no. The moderator must force a devil's advocate if nobody
disagrees in the first round, and every key claim must show its evidence or
say "this is opinion". Finally, each session can leave a meeting-minutes file
under `docs/meetings/` that you approve line by line; its conclusions reach an
ADR only through the normal handoff, never by the roundtable writing the ADR
itself. Cost: one more document type to maintain and a few minutes of writing
per session.

## Alternatives considered

- **Minutes as a fixed section inside the ADR** — rejected: the user wants the
  discussion record itself durably traceable, and pre-decision stress tests
  have no ADR to host them yet.
- **Minutes as gitignored process memory (`docs/research/`)** — rejected:
  conclusions would lose their source when the record is ignored, violating
  the evidence culture.
- **Gate-tier trigger (no roundtable, no gate)** — rejected: conflicts with
  the attention protocol; the decision-brief gate already owns the decision
  surface, and a second mandatory ritual adds cost without evidence.
- **Rename the skill to `osp-roundtable`** — rejected: breaks existing
  references for no semantic gain; the description carries the meaning.
- **Default to independent separate-agent mode for all rounds** — rejected:
  cost and complexity for beginners; inline with a devil's-advocate rule gets
  most of the benefit.

## Consequences

- Positive: roundtables happen when they matter, not only when remembered;
  claims and decisions are distinguishable by evidence; conclusions survive
  the session in a reviewable, committable record; the decision-brief gate
  gains a high-quality upstream input.
- Negative / costs: a new document type needs docs-index, watchdog, and
  `docs/README.md` handling; minutes add writing effort per session; the
  moderator carries a detection duty that is judgement-based, not mechanical.
- Follow-ups: implementation tracked by
  [Spec 2026-12-05-roundtable-minutes-implementation](../specs/2026-12-05-roundtable-minutes-implementation.md);
  route files gain trigger references; the plugin rebuild remains deferred
  until all workflow sessions land.

## Refs

- Decision-brief and teaching layer: [ADR 2026-12-03-decision-support-and-teaching-layer](2026-12-03-decision-support-and-teaching-layer.md)
- SAD top-level architecture: [ADR 2026-12-04-sad-as-top-level-architecture](2026-12-04-sad-as-top-level-architecture.md)
- Attention protocol: [06 Runtime view](../sad/06_runtime_view.md)
- External reference: BMAD-METHOD `bmad-party-mode` (https://github.com/bmad-code-org/BMAD-METHOD)
