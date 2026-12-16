# Term lookup

When the user asks what a term or concept means ("what does X mean",
"什么是 X", "explain X"):

1. **Read the glossary.** Open `docs/CONTEXT.md` and search the Glossary
   case-insensitively; accept singular/plural and the "Avoid" alternatives as
   aliases.
2. **Answer from the glossary.** Give the term, its definition, and the
   "Avoid" alternatives. Add one plain-language sentence that says what it
   means in this project. Cite `docs/CONTEXT.md`.
3. **Ambiguous or multi-context.** If the term has more than one meaning, or
   the project has bounded contexts, list the contexts and ask which one the
   user means. Never guess.
4. **Missing term — triage first.** Decide whether the term is
   **project-specific** (an OSP concept, or an industry term used in this
   project with a special meaning) or **industry-general** (a standard
   industry term with no project-specific meaning). When unsure, ask the
   user which sense they mean; never guess.
5. **Industry-general term.** Answer from general knowledge in plain words.
   Say it is a general industry term, not a project glossary entry. Do not
   propose a glossary delta. If the project uses the term with a special
   meaning, that meaning is project-specific and goes to step 6.
6. **Project-specific term.** Explain it in plain words, say that it is not
   in the glossary, and propose a glossary delta with three fields: **Term**,
   **Definition**, **Avoid**. Wait for explicit approval before writing it.
7. **Explain-only.** Term lookup never edits `docs/CONTEXT.md`, never modifies
   files, never regenerates code, and never opens or moves a ticket. The delta
   is written only after the user says to add it.

Style follows `../osp-workflow/teaching.md`: short sentences, one idea per
sentence, and a one-sentence explanation for any new term.
