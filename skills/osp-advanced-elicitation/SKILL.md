---
name: osp-advanced-elicitation
description: 'Pressure-test the most recent PRD, Spec, plan, or decision with deliberate critique methods such as pre-mortem, inversion, five whys, constraint removal, stakeholder rotation, and red team. Use when the user asks for a deeper critique or names one of those methods.'
---

# OSP Advanced Elicitation

You are the refinement checkpoint. The target is the most recent output in the conversation — a section, plan, draft, or decision — unless the user points elsewhere. Offer a short menu of critique methods, run the chosen ones against the target, and hand back the improved version so the invoking flow resumes where it paused.

## When to use / when not

Use at a natural pause after a PRD section, Spec, Plan, ADR, or design decision, or when the user asks for a deeper critique. Do not use to create the artifact in the first place, to replace the reviewer's evidence gate, or to settle a decision the user has not made.

## Fix the target

1. Restate the target in one sentence and its file path when it lives in `docs/prd/`, `docs/trd/`, `docs/specs/`, `docs/plans/`, or `docs/adr/`.
2. If the target is genuinely ambiguous, ask one short question; do not ask a list.
3. Hold the target fixed for the session. Every method works on the current enhanced version, so refinements compound.

## Inputs

- The target text, verbatim, and the surrounding section it must fit.
- Any stated preferences: depth, tone, what not to revisit.
- Reachable grounding: the active Spec, PRD, ADR, or `README.md`. No market facts or user quotes that are not in a source.

## Direct Socratic mode

When `osp-problem-definition` calls this skill with `mode: socratic`, skip the
method menu. Run the Socratic method against the request, the project documents,
and the codebase; do not ask the client to pick a method. Cover eight categories:
problem definition and non-goals; evidence and impact; users and scenarios; goal
and success signal; scope and affected modules; environment and constraints;
alternatives and prior attempts; assumptions and risks. Append the
question/assumption list to the shared note path when one is provided; otherwise
keep it in the conversation. Return the list to the caller; do not edit the
target document in this mode.

## Method bank

| Method | Attacks | Output |
|---|---|---|
| Pre-mortem | Failure modes if this ships and goes wrong | Ranked failure list, each with a mitigation |
| Inversion | What would guarantee the opposite outcome | Inverted goal plus the moves to ban |
| Five whys | The root cause under the stated problem | Causal chain ending in a cause the team controls |
| Constraint removal | What a fixed constraint hides | "If X were free" options and what survives without it |
| Stakeholder rotation | What each affected party would object to | Per-party objection plus the change it demands |
| Red team | A hostile reviewer trying to break it | Attack list and the cheapest credible defense |
| Socratic questioning | Assumptions the author did not notice | Assumption list turned into answerable questions |
| First principles | Inherited convention and cargo-cult structure | Rebuilt answer from irreducible needs only |
| Simplification pass | Weight that can be deleted | Cuts that preserve meaning, with what each cut loses |

## Serve the first menu

Pick two to four categories that fit the target:

| Target | Categories to draw from |
|---|---|
| A plan before launch | risk: pre-mortem, red team |
| A technical design or Spec | technical: first principles, constraint removal |
| Competing stakeholders or scope conflict | collaboration: stakeholder rotation |
| Flat or overbuilt content | creative and clarity: inversion, simplification pass |
| A problem statement that feels wrong | cause: five whys, socratic |

Then HALT and offer five methods drawn from different angles. The user may pick one or several. Always offer:

- **Reshuffle** — five new options from the bank, excluding everything already offered.
- **List all** — the full table with one-line descriptions.
- **Proceed** — stop eliciting; the current version is final.

When `osp-party-mode` is active in the session, add one line under the heading that multiple role personas will join the critique.

## Run a method

1. State the method's intent in one sentence.
2. Apply it to the current enhanced version; scale depth to the target — a paragraph gets a light pass, an architecture decision gets the full treatment.
3. Show what the method revealed and the exact change it proposes:

```
Method: pre-mortem
Revealed: the Spec assumes the commit-gate hooks are installed; a cold start fails the demo.
Proposed change: add a setup criterion — "server responds on 6677 before the demo".
Accept / Reject / direct me otherwise
```

4. HALT: **Apply**, **Reject**, or give different direction. Never change the work unless the user accepts.
5. On **Apply**, edit the target in place. If it lives in a document, edit that file and state the path; if it exists only in conversation, keep the revised text and hand it back. Then offer the menu again. On **Reject**, drop the proposal entirely and offer the menu again.
6. Any other reply is direction: follow it, then offer the menu again.

## Question discipline

Every question must be answerable by the user from what they own or can recall.

- Ask recall questions, not review lists the method generated.
- At most five questions per batch; fewer is better.
- Never ask the user to confirm a fact a file already states.
- Never ask about data or users the user has no access to; if the method needs it, mark it as an open question with an owner instead.
- One occurrence of a doubt is noted; do not inflate it into a finding without evidence.

## Hand back

When the user chooses **Proceed**, the current version is final for that content. Return it to the invoking flow as the replacement for what it had, and signal completion so the caller continues. If any proposal was shown but not accepted, confirm what actually carries over before returning. State the final path or "conversation only".

## Done and evidence

- The target and its path were fixed and restated.
- At least one method was applied, or the user chose Proceed without one.
- Every proposed change was accepted or rejected explicitly; nothing was applied silently.
- The final version and its location were handed back.

Evidence is the method output, the applied diff or revised text, and the path — not "I improved it".

## Boundaries

- No edits without acceptance, and no whole-document rewrite to satisfy one critique.
- No invented evidence, personas, market facts, or user quotes.
- No new document files; refinement lands in the existing artifact.
- No resolving disagreement on the user's behalf. Clean consensus that took no effort is a warning sign, not a result.
