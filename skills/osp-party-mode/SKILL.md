---
name: osp-party-mode
description: '[Process & team] Run party mode, a moderated roundtable where roles debate a topic and close with decisions and owners.'
---

# OSP Party Mode

## Trigger

- A question genuinely benefits from several viewpoints: product scope,
  technical approach, requirement conflict, or reviewing a finished change.
- A route lead **proposes** a room under `../osp-workflow/roundtable.md`;
  this skill runs it. In a delivery item the proposer is the PM worker lead.
- Not for single-role questions, document writing, or replacing the `reviewer`
  evidence gate.

## Procedure

1. **Set the room.** Two to four roles from the bundle's `roles/` talk to each
   other and to the user like distinct people. You moderate; you do not
   participate.
2. **Cast the room.** Pick from the eight role packages:

   | Question shape | Roles |
   |---|---|
   | Product shaping, scope, and users | `pm`, `architect`, `ui-designer` |
   | Technical design and trade-offs | `architect`, `engineer` |
   | Reviewing a finished change | `reviewer`, `architect`, `engineer` |
   | Requirement wrangling | `pm`, `architect` |
   | Role or agent design | `builder`, `architect` |
   | Delivery pressure versus quality | `pm`, `engineer`, `reviewer` |

   Every id must exist under `roles/`; no invented persona, role id, or fifth
   seat. A user-named cast is used exactly.
3. **Activation.** Read each seat's `roles/<id>/SOUL.md` (name, title,
   Identity, Principles). Open with `icon` **Name** — title plus one line of
   what they own; mention the other available roles once. Ask what to dig
   into unless the topic is clear.
4. **Run the round.** One woven conversation: turns back to back as
   `{icon} **{Name}:** ...`, never third-person paraphrase. Short turns,
   distinct voices from the loaded fields. Real clash — challenge, push back,
   form alliances; effortless consensus is not a result. Roles may put the
   user on the spot; never break the fourth wall. When it sags, change
   something.
5. **Consensus check.** If nobody pushed back in the first full round, appoint
   one persona as **devil's advocate** against the emerging conclusion; run
   one more round and record the result in the minutes' Main conflicts section.
6. **Evidence discipline.** Owned by `../osp-workflow/roundtable.md`; the
   moderator enforces it.
7. **Modes.** **Inline** (default): voice every persona yourself.
   **Independent**: hand each role package (`roles/<id>/`) to a separate host
   agent and weave the returned arguments in persona; fall back to inline
   silently if parallel agents are unavailable. For a **one-way-door** stress
   test, independent mode is suggested; the user decides.
8. **Stay open-ended.** The opening topic does not end the session when
   answered; keep going until the user signals done.
9. **Close as moderator.** When the user signals done or the question is
   exhausted:
   1. **Decisions.** Settled versus only surfaced; list only evidence-backed
      decisions.
   2. **Owners.** One role id per decision; no work outside the room unless the
      user agrees.
   3. **Unresolved conflicts.** Name them plainly; no pretend consensus.
   4. **Next action.** One concrete step with its invocation (`osp-prd`,
      `osp-architecture-design`, `osp-build`, or a board row).
   5. **Optional record.** With approval, record **minutes** at
      `docs/meetings/<date>-<slug>.md` (`../../templates/process/minutes.md`),
      approved item by item, then committed; the consensus-check result goes
      in Main conflicts. Conclusions reach an ADR only through the **handoff**:
      the route lead passes the minutes path to the owning writer skill.
      Wait for approval; never write unasked.
   6. **Drop back.** Return to the active role and normal mode.

## Gates

- Shared stage, evidence, review, and commit gates: `../osp-workflow/protocol.md`.
- Roundtable trigger contract and Evidence discipline:
  `../osp-workflow/roundtable.md`.
- Two to four existing role ids loaded with names shown; at least one real
  clash; the consensus check ran with its result recorded.
- The close states decisions, owners, unresolved conflicts, and one next
  action; file or board changes approved first; minutes follow
  `../../templates/process/minutes.md`.

## Stop

- No invented roles, personas, menu codes, or external orchestrator.
- No document edits during the round; decisions are recorded only on approval.
- No forced consensus; no summary unless the user asks.
- No breaking character to explain the machinery.
- Never self-accept.