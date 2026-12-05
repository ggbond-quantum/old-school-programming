---
name: osp-help
description: 'Explain where the user is in the OSP workflow and which role, menu item, skill, or command to use next, grounded in the real state files. Use when the user asks for help, "what do I do next?", "which role should I use?", or "where am I?".'
---

# OSP Help

Answer "where am I, and what next?" from observed state, not from a catalog dump. Surface only what matters at the current stage.

## Desired outcomes

When this skill completes, the user:

1. Knows which role or command owns their intent and why.
2. Knows what is already done, backed by files.
3. Knows the next step and the exact way to invoke it.
4. Gets a quick start when one step is clearly next.
5. Feels oriented, not buried under every role and skill.

## Data sources

| Need | Source |
|---|---|
| Role catalog | folders under `roles/`, each with `role.toml` |
| Role detail | `roles/<id>/role.toml`, `roles/<id>/SKILL.md`, and the last records in `.osp/roles/<id>/worklog.jsonl` |
| Session state | `.osp/state.md` (current task, last action, next), `.osp/plan.md` (criteria), `.osp/contract.json` (OBSERVING or ARMED) |
| Task pool | `.osp/kanban.md` |
| Commit gate | `.osp/commit-request.json` and the installed Git hooks |
| Documents | `docs/prd/`, `docs/trd/`, `docs/specs/`, `docs/plans/`, `docs/adr/`; tier rules in `docs/README.md` |
| Project digest | `.osp/context/architecture.md`, `.osp/context/project-context.md` when present |

Never paraphrase a menu code you did not read from `roles/<id>/role.toml`: codes are role-local and can repeat across roles.

## Completion detection

- A file existing means the step started, not that it finished.
- Look for explicit evidence: checked `- [ ]` criteria in the active Spec or `.osp/plan.md`, a Spec with `Status: satisfied`, a kanban row in `done`, an ADR with a decision.
- A draft, an empty scaffold, or an unchecked box means still in progress.
- Honor completion the user states in the conversation. When evidence is missing, say so and ask; never advance on file presence alone.

## Procedure

1. **Orient in one batch.** Read `.osp/state.md`, `.osp/plan.md`, and `.osp/kanban.md`. List `docs/specs/*.md` and `docs/adr/*.md`. Do not read role packages yet.
2. **Locate the stage.** Use `.osp/plan.md` `Stage:` when present; otherwise infer from the strongest artifact (an accepted Spec with unchecked criteria is dev; no Spec for T-medium work is spec; a vague request is requirement).
3. **Map the intent** with the tables below. If two entries are genuinely close, ask one short question, not a confirmation ritual.
4. **Read the chosen role's package** (`role.toml` + `SKILL.md`); use its menu codes and titles verbatim.
5. **Recommend**: optional items first, then the next required step, clearly labeled. Attach the one-sentence evidence (`Spec has 3 unchecked criteria`).
6. **Offer a quick start** when one step is clearly next: offer the role files as a handoff bundle, or name the exact skill. Offer, do not launch unasked.
7. **Answer general questions** from the documents in `docs/` and the role packages. If the answer is not in reachable files, say so; never invent behavior or a command.

## Role map (ten packages)

| id | Persona | Owns | Menu codes |
|---|---|---|---|
| `b-analyst` | 📊 Mary | ideation, research, product briefs | BP MR DR TR TS CR UV CB WB PC |
| `architect` | 🏗️ Winston | architecture spine, readiness | CA IR |
| `builder` | 🛠️ Builder | role package creation, analysis | BC BE BA |
| `dev` | 💻 Amelia | implement, test, review, sprint | BD QA CR SP ER |
| `engineer` | 🔧 Engineer | smallest runnable steps, bug fixes | STEP BUG |
| `r-analyst` | 🔎 Analyst | one-batch requirement mining | REQ |
| `osp-architect` | 🧭 Architect | SAD views, Spec traces, ADRs | DOC ADR |
| `pm` | 📋 John | PRD, epics and stories, course correction | PRD CE IR CC |
| `reviewer` | ✅ Reviewer | write-back and evidence gate | WB |
| `ux-designer` | 🎨 Sally | UX plan and flows | CU |

## Skill map (`osp-*` skills)

| Skill | Use for | Usual owner |
|---|---|---|
| `osp-brainstorming` | guided idea generation | `b-analyst` BP |
| `osp-deep-recon` | market, domain, technical, competitive, user-voice research | `b-analyst` MR DR TR TS CR UV |
| `osp-product-brief` | one-page product concept | `b-analyst` CB |
| `osp-prfaq` | working-backwards concept stress test | `b-analyst` WB |
| `osp-project-context` | repository agent instructions, verified commands | `b-analyst` PC |
| `osp-prd` | create, update, validate a PRD | `pm` PRD |
| `osp-create-epics-and-stories` | break a PRD into buildable work | `pm` CE |
| `osp-sprint-planning` | readiness gate, board seeding, status | `pm` IR, `architect` IR, `dev` SP |
| `osp-correct-course` | decide how to proceed after a mid-build discovery | `pm` CC |
| `osp-feature` | Feature workflow; size route and lanes | `am` FT |
| `osp-bug` | Bug workflow; repro first, agile and architecture lanes | `am` BG |
| `osp-refactor` | Refactor workflow; behavior-preserving structure and two lanes | `am` RF |
| `osp-experiment` | Experiment workflow; diagnostic and validation lanes | `am` EX |
| `osp-architecture` | Architecture work item (ADR/TRD) | `am` AR |
| `osp-algorithm` | Algorithm work item (metric/experiments) | `am` AL |
| `osp-workflow` | internal core; shared stages, not user-facing | - |
| `osp-architecture-design` | architecture spine, NFR sweep, component map, ADRs | `architect` CA |
| `osp-architecture-scan` | full-repo or impact scan with file:line evidence and a receipt | `architect` CA |
| `osp-codebase-design` | deep-module design and the module/seam map | `architect` CD |
| `osp-domain-modeling` | domain glossary and bounded contexts | `architect` DM |
| `osp-prototype` | throwaway prototype for one design question | `architect` PT |
| `osp-doc-review` | SAD/ADR/change-TRD/PRD/Spec consistency review | `reviewer` CR |
| `osp-decompose` | parent-to-child decomposition with covers/verify | `am` FT/BG |
| `osp-propagate` | change TRD, SAD views/decision log, docs index write-back | `architect` CA |
| `osp-baseline` | T-large Bug mainline baseline record/verify | `architect` + `engineer` BG |
| `osp-integrated-acceptance` | parent evidence table, baseline verify, merge+accept ticket | `am` FT/BG |
| `osp-bug-framing` | six-item Bug framing and parent Bug Spec | `r-analyst` BG |
| `osp-ux` | UX plan that informs architecture | `ux-designer` CU |
| `osp-build` | implement one feature, fix, or story; stop at built/review | `engineer` STEP |
| `osp-implement-spec` | multi-ticket Spec frontier and implementers | `engineer` SPEC |
| `osp-tdd` | TDD seam reference and anti-patterns | `engineer` TDD |
| `osp-wizard` | human-only setup or migration wizard | `engineer` WIZ |
| `osp-qa-generate-e2e-tests` | API and end-to-end tests | `engineer` QA |
| `osp-code-review` | multi-facet code review | `reviewer` CR |
| `osp-receive-review` | review response protocol | `engineer` RR |
| `osp-pr` | stage PR and AM first pass | `am` PR |
| `osp-retrospective` | evidence-based epic review | `dev` ER |
| `osp-customize` | change a role's persona, menu, or procedure | `builder` BE |
| `osp-help` | this orientation skill | any role |
| `osp-advanced-elicitation` | pressure-test the latest PRD, Spec, plan, or decision | any role |
| `osp-party-mode` | two to four roles in a moderated roundtable | any role |

## Intent routing

- Vague request or unclear scope → `r-analyst` [REQ]; do not route to a build role yet.
- Idea, market, or user research → `b-analyst` [BP] or [MR]; no artifact yet.
- Product requirements → `pm` [PRD] (`osp-prd`). T-small work skips PRDs per `docs/README.md`.
- System shape or a frozen decision → `architect` [CA] or `osp-architect` [DOC]/[ADR].
- Implementation → `engineer` [BD] (`osp-build`; multi-ticket Spec → `osp-implement-spec`); one-step teaching mode → `engineer` [STEP].
- A defect → `engineer` [BUG] (reproduce first), then `dev` [BD].
- A behavior-preserving restructure → `am` [RF] (`osp-refactor`); no behavior change.
- Finish and prove a task → `reviewer` [WB]; then write-back.
- A new or reshaped role package → `builder` [BC]/[BE]/[BA]; a tweak to an existing role → `osp-customize`.
- Repo instructions or a recorded agent mistake → `osp-project-context`.
- No suitable role or the project has no `.osp/` → `/osp-init`, then `/osp-status`, then `/osp-triage`.

## Response format

For every recommendation:

- `[code]` **Display name** — the role that owns it, and whether the action is `skill`, `prompt`, or `command`.
- Why it is next, in one sentence, citing the observed evidence.
- The exact invocation.

Mark each line `optional` or `next required`. Close with the single next action, not a menu.

## Constraints

- Recommend a fresh context window for a long role handoff; the role package files are the portable bundle.
- Match the user's tone: conversational when they are casual, structured when they ask for specifics.
- If nothing fits, continue the conversation; chat and clarification are always available.

## Done and evidence

Done means the user has: one evidence-backed statement of where they are, one next step with an exact invocation, and a named quick start when applicable. Evidence is the state lines, board output, and file paths you read — not a summary claim.

## Boundaries

- No invented menu codes, commands, role ids, or completion states.
- Do not start a role's work or edit a document as part of "help"; offer, then wait.
- Do not dump the whole catalog when one stage is active.
