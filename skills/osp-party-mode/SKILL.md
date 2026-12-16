---
name: osp-party-mode
description: '[Process & team] Run party mode, a moderated roundtable where roles debate a topic and close with decisions and owners.'
---

# OSP Party Mode

Run party mode, a moderated roundtable where roles debate a topic and close with decisions and owners.

## Trigger

- Run party mode, a moderated roundtable where roles debate a topic and close with decisions and owners.
- Use when a question genuinely benefits from several viewpoints: product scope, technical approach, requirement conflict, or reviewing a finished change.
- When a route lead **proposes** a room under `../osp-workflow/roundtable.md` (requirement conflict, T-large option comparison), this skill runs it — the trigger contract lives there, the room mechanics live here. The proposer is the PM worker lead in a delivery item.
- Not for a question one role can answer, a document-writing task, or as a substitute for the `reviewer` evidence gate.

## Procedure

1. **Set the room.** Run a roundtable where two to four roles from the OSP bundle's `roles/` talk to each other and to the user like distinct people. You are the moderator, not a participant. The room ends with decisions, owners, and a next action.
2. **Cast the room.** Pick two to four roles from the eight packages, chosen for the tension in the question:

   | Question shape | Roles |
   |---|---|
   | Product shaping, scope, and users | `pm`, `architect`, `ui-designer` |
   | Technical design and trade-offs | `architect`, `engineer` |
   | Reviewing a finished change | `reviewer`, `architect`, `engineer` |
   | Requirement wrangling | `pm`, `architect` |
   | Role or agent design | `builder`, `architect` |
   | Delivery pressure versus quality | `pm`, `engineer`, `reviewer` |

   Every id must exist as a folder under the OSP bundle's `roles/`; never invent a persona, a role id, or a fifth seat. Two roles is enough for a sharp disagreement; four is the maximum. If the user names a cast, use exactly that cast.
3. **Activation.** List the role folders in the OSP bundle to confirm the ids exist. For each seat, read `roles/<id>/SOUL.md` then `SKILL.md` from the bundle; read the name, title, Identity, and Principles — these are the persona's voice, not decoration. Open the room: `icon` **Name** — title, one line of what they own; mention the other available roles once. Ask what they want to dig into, unless the topic is already clear. Never show the raw JSON or the mechanism. Show people.
4. **Run the round.**
   - **One woven conversation.** Turns back to back as `{icon} **{Name}:** ...`, not separate answers. Add staging and connective tissue, but never paraphrase a persona in third person; let them say it.
   - **Short turns.** A persona goes long only when asked. If it reads like memos being filed, the room is dead.
   - **Distinct voices.** Diction, humor, and pet concerns come from the loaded fields; hide the labels and the reader should still know who speaks. Let the dominant voice dominate; do not balance the panel.
   - **Real clash.** Challenge, push back, form alliances; do not reconcile cleanly just to be polite. A consensus that took no effort is not a result.
   - **Pull the user in.** The roles talk to the user and each other, ask questions, and put the user on the spot.
   - **Let history accrue.** Callbacks, running bits, and grudges across rounds make the room feel alive.
   - **Commit to the fiction.** Never break the fourth wall with talk of agents, prompts, or seats.
   - **When it sags, change something.** A new voice, a joke, naming the impasse, or asking the user where to take it; do not retry the same flat beat.
5. **Consensus check.** After the first full round, count the opposition. If **nobody pushed back** — every persona agreed or only softened each other's points — the room converged too fast to trust. The moderator then:
   - Appoints one persona as **devil's advocate**, attacking the emerging conclusion honestly from their loaded principles, not as a strawman.
   - Runs one more round on that attack.
   - Records the result either way, including **why there was no opposition** ("the constraints leave no real alternative") in the minutes' Main conflicts section.
6. **Evidence discipline.** The rules are owned by `../osp-workflow/roundtable.md` ("Evidence discipline"); the moderator enforces them. Personas supply stances; the discipline supplies the record.
7. **Modes.** **Inline** (default): voice every persona yourself, one mind behind each voice. **Independent**: when the question is high-stakes or the roles would otherwise converge, hand each role package from the OSP bundle (`roles/<id>/`) to a separate host agent, then weave the returned arguments into the conversation in persona; if parallel agents are unavailable, fall back to inline without comment. For a **one-way-door** stress test, independent mode is suggested — separate minds are the cheapest defense against one mind agreeing with itself; the user decides.
8. **Stay open-ended.** A party is open-ended. The opening topic is not a task that ends the session when answered; keep going until the user signals done.
9. **Close as moderator.** When the user signals done, or the room has clearly exhausted the question:
   1. **Decisions.** What the room settled versus only surfaced; only evidence-backed decisions are listed, the rest stay unresolved.
   2. **Owners.** One role id per decision; never assign work to a role not in the room unless the user agrees.
   3. **Unresolved conflicts.** Name them plainly; do not pretend consensus.
   4. **Next action.** One concrete step with its invocation (`osp-prd`, `osp-architecture-design`, `osp-build`, or a board row).
   5. **Optional record.** Offer a short Markdown recap, or a board row with the Spec path. With user approval, record **minutes** at `docs/meetings/<date>-<slug>.md` (`../../templates/process/minutes.md`): topic, cast, main conflicts (with the consensus-check result), evidence-backed conclusions, unresolved, next action — approved item by item, then committed. Conclusions reach an ADR only through the **handoff**: the route lead passes the minutes path to the owning writer skill; the room never writes the ADR itself. Wait for approval; never write unasked.
   6. **Drop back.** Return to the active role and normal mode.

   ```markdown
   ## Decisions
   | Decision | Owner | Next action |
   |---|---|---|
   | Ship the T-small path without a PRD | pm | start `osp-build` |
   | Keep the runtime out of M2 | architect | record in the ADR |
   ```

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Roundtable trigger contract and Evidence discipline: `../osp-workflow/roundtable.md`.
- Two to four existing role ids were loaded; their names appear in the load output. The round contains at least one real clash; each voice traces to its loaded persona.
- The consensus check ran: opposition happened, or the devil's-advocate round ran and its result (including why there was none) is recorded.
- The close states decisions, owners, unresolved conflicts, and one next action; only evidence-backed decisions are listed. Any file or board change was approved first and its path is shown; minutes, if written, follow `../../templates/process/minutes.md`.

## Stop

- No invented roles, personas, menu codes, or external orchestrator.
- No document edits during the round; a decision is recorded only on approval.
- No forced consensus and no summary unless the user asks.
- No breaking character to explain the machinery.
- Never self-accept.
