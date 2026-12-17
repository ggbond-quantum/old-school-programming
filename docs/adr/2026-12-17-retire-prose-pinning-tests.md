---
id: adr-2026-12-17-retire-prose-pinning-tests
type: adr
work_item: null
status: accepted
supersedes: null
owner: client
created: 2026-12-17
---

# ADR: Retire prose-pinning tests repo-wide

- Date: 2026-12-17
- Status: accepted (client decision 2026-12-17: "两份都接受，开始实施")
- Related: [ADR 2026-12-16 osp-workflow theme reorganization](2026-12-16-osp-workflow-theme-reorganization.md) — its invariant "moved text keeps its pinned wording where tests assert it" is retired by this ADR; [ADR 2026-12-17 register osp-dispatch](2026-12-17-register-osp-dispatch-skill.md) (its test edits follow this policy).

## Context

A large share of the pytest suite asserts that specific English sentences
from Markdown contracts appear verbatim in specific files ("prose pins"),
e.g. asserting the exact receipt-path sentence or a duty-prose phrase.
These tests pin wording, not behavior:

- They pass while the documented process is broken, and fail when harmless
  wording improves — false confidence plus churn.
- Every contract reorganization pays a test-edit tax: the 2026-12-16 theme
  reorganization had to re-point pins in ten-plus test files and even froze
  wording ("moved text keeps its pinned wording") to keep them green.
- Document quality already has owners: `osp-doc-review`, the
  one-owner-per-rule duplicate scan, and client/reviewer gates. Pytest
  cannot judge whether a sentence is a good rule.

Client decision (2026-12-17): "有些测试一点用也没有" — abolish prose
pinning across the whole repository, not just the dispatch-related files.

## Decision

1. **No test asserts an English prose sentence from a document.** Tests may
   not require a quoted sentence or sentence fragment of contract prose to
   appear in a Markdown file.
2. **Two kinds of document checks remain legitimate:**
   - **Structure:** file/directory existence, the registered skill surface
     (names, count, phase labels, trigger words in descriptions), section
     headings (`## Procedure`, `## Stop`), reference-link paths, template
     front-matter keys.
   - **Script behavior:** running `scripts/*.py` and asserting exit codes,
     refusals, and output records (JSONL, board notes, briefs).
3. **Negative guards may stay:** a small set of absence checks for forbidden
   concepts (`relay`, `client_interaction`, `direct` mode) outside their
   prohibition statements — these guard a reversed decision, not wording.
4. **Existing prose pins are deleted or rewritten** to a structural or
   behavioral check per the audit list in the companion Spec; a pin with no
   meaningful structural/behavioral core is deleted outright, not replaced
   by a new pin. Cross-file duplicate-sentence scans (one-owner-per-rule)
   are not prose pins and stay.
5. **Doc correctness ownership:** review gates own rule quality; the suite
   owns structure and script behavior. Future specs must not add prose pins.

## Plain-language summary (mandatory, ≤ 150 words)

Many automated tests currently check that exact English sentences from the
rulebooks appear in exact files. That guards wording, not correctness: the
tests stay green when a rule is bad and go red when someone merely rewords
it, and every rulebook reorganization forces a wave of test edits. This
decision removes that whole class of test. What remains: checks that the
right files, skills, and section headings exist; checks that the automation
scripts actually behave (refuse bad input, write the right records); and a
few guards that forbidden concepts like a relay role never reappear.
Deleting a useless test is allowed — no replacement sentence-check is
created. Rule quality is judged by document review and the client gates,
which can read meaning; pytest keeps guarding structure and machinery.

## Alternatives considered

- Keep pins and update wording on every move — rejected: perpetual churn
  and false confidence; the theme reorganization already paid this tax.
- Move pins into a docs-lint script — rejected: same wording-freeze problem
  under a different runner.
- Clean only dispatch-related tests — rejected by the client: the problem
  is repo-wide ("全仓库散文钉住都清").

## Consequences

- Positive: doc edits no longer break the suite; reorganizations stop
  freezing wording; the suite shrinks to checks that can actually fail for
  real defects.
- Negative / costs: wording drift and accidental rule deletion are no
  longer mechanically caught — mitigated by structure checks, review gates,
  and the duplicate scan; one audit + cleanup pass over tests/.
- Follow-ups: implement per
  `docs/specs/2026-12-17-retire-prose-pinning-tests.md` after client
  acceptance; write back SAD 09 decision log.