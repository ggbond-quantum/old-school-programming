# OSP Prototype

## Overview

A prototype is **throwaway code that answers a question**. The question
decides the shape; the output is learning, and the validated decision goes to
the TRD or an ADR.

## Pick a branch

- **"Does this logic / state model feel right?"** → one shareable HTML file
  with free-play controls and tabbed guided walkthroughs; push the state
  machine through cases hard to reason about on paper.
- **"What should this look like?"** → several radically different UI
  variations on one route, switchable via a URL search param and a floating
  bottom bar.

Ambiguous question, unreachable client: default to the branch matching the
surrounding code (backend → logic; page/component → UI) and state the
assumption at the top.

## Rules for both branches

1. Throwaway from day one, clearly named, near where it will be used.
2. Trivial to run: one task-runner command (UI) or a single HTML file (logic).
3. No persistence by default; if the question needs a database, use a scratch
   DB or a clearly named "PROTOTYPE, wipe me" file.
4. No tests, error handling beyond runnability, abstractions, or polish.
5. Render the full relevant state after every action or variant switch.
6. Capture the verdict: fold the decision into the TRD/ADR, keep the
   prototype on its branch as a primary source, leave a pointer in the
   Spec/TRD; `main` keeps only the decision.

## OSP branch and capture

- Branch `prototype/<K>-<slug>` out of `main`; never merge to `main` or the
  parent Feature branch.
- The architect writes the validated decision into the TRD/ADR; the prototype
  itself is not a decision.
- A rejected idea is still a result: record the verdict and the question.

## Procedure

1. Name the question in one sentence; pick the branch and state why.
2. Build the smallest runnable prototype at the right location.
3. Run it with the client; surface the state.
4. Record the verdict: learned, changed, still open.
5. Fold the decision into the TRD/ADR via the architect; keep the branch and
   leave the pointer.

## Boundaries

- No production code, persistence (unless the question needs it), or polish.
- No architecture decision by itself; no prototype on `main`.

## Done and evidence

- Question and branch stated; runs with one command or one file; state
  visible after each action; verdict and decision recorded in the TRD/ADR.
- Evidence: branch name, run command, verdict, decision path, Spec/TRD
  pointer.