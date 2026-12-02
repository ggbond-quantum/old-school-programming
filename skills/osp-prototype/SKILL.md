---
name: osp-prototype
description: 'Build a throwaway prototype to answer one design question: a logic/state-model walkthrough or several UI variations. Use when a design question cannot be settled on paper. Not for production code, polished UI, or architecture decisions by itself.'
---

# OSP Prototype

## Overview

A prototype is **throwaway code that answers a question**. The question decides
the shape. This skill produces learning, not product code; the validated
decision goes to the TRD or an ADR.

## Pick a branch

Identify which question is being answered, using the prompt, the surrounding
code, or by asking the client if they are reachable:

- **"Does this logic / state model feel right?"** → build a single shareable
  HTML file with free-play controls and tabbed guided walkthroughs. Push the
  state machine through cases that are hard to reason about on paper.
- **"What should this look like?"** → generate several radically different UI
  variations on one route, switchable through a URL search param and a floating
  bottom bar.

If the question is genuinely ambiguous and the client is unreachable, default to
whichever branch matches the surrounding code (backend module → logic; page or
component → UI) and state the assumption at the top of the prototype.

## Rules that apply to both

1. **Throwaway from day one, and clearly marked.** Put the code close to where
   it will be used, but name it so a casual reader sees it is a prototype.
2. **Trivial to run.** One command from the project's task runner for a UI
   prototype; a single HTML file for a logic demo. No setup thinking.
3. **No persistence by default.** State lives in memory. If the question
   involves a database, use a scratch DB or a clearly named "PROTOTYPE, wipe me"
   file.
4. **Skip the polish.** No tests, no error handling beyond runnability, no
   abstractions.
5. **Surface the state.** After every action or variant switch, render the full
   relevant state so the client can see what changed.
6. **Capture it when done.** Fold the validated decision into the TRD or ADR,
   keep the prototype on the throwaway branch as a primary source, and leave a
   pointer in the Spec or TRD. `main` keeps only the decision.

## OSP branch and capture

- Branch: `prototype/<K>-<slug>`, out of `main`; never merge it to `main`.
- The prototype does not enter the parent Feature branch.
- The validated decision is written by the architect into the TRD/ADR; the
  prototype itself is not an architecture decision.
- If the prototype rejects the idea, record the verdict and the question it
  settled; a rejected idea is still a result.

## Procedure

1. Name the question in one sentence.
2. Pick the logic or UI branch and state why.
3. Build the smallest runnable prototype at the right location.
4. Run it with the client; observe and surface the state.
5. Record the verdict: what was learned, what changed, what remains open.
6. Fold the validated decision into the TRD/ADR via the architect.
7. Keep the prototype on `prototype/<K>-<slug>` and leave the pointer.

## Boundaries

- No production code, no tests beyond runnability, no polish.
- No architecture decision by itself; the architect records the decision.
- No persistence unless the question explicitly involves it.
- No prototype on `main`; no merge into the Feature branch.
- No Handoff section; external routing belongs to the role preflight and
  `.osp/capabilities.md`.

## Done and evidence

- The question and the chosen branch are stated.
- The prototype runs with one command or one file.
- The full relevant state is visible after each action or variant switch.
- The verdict and the validated decision are recorded in the TRD/ADR.
- The prototype sits on `prototype/<K>-<slug>` with a pointer from the Spec/TRD.
- Evidence: the branch name, the run command, the verdict, and the decision path.
