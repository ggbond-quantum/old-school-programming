# OSP Core Rules (Old-School Programming · standing orders)

> Enforcement tiers: [advisory] = always-on guidance, [hook-driven] = machine-enforced by .trae/hooks.json.
> Deliberately minimal. Full rules and teaching notes live in the old-school-programming skill and the /osp-why command.

## Coding behavior (the old school)

- [advisory] Break tasks into very small steps. Deliver one step at a time — never hand out code for later steps in advance.
- [advisory] Every step must run. Attach the three essentials to each step: what this step does, what the new code does, and what a successful run should show.
- [advisory] Basic, readable syntax first. No unnecessary advanced constructs, deep wrappers, or abstractions.
- [advisory] Later steps modify the previous version. Never rewrite working code or rename variables without cause.
- [advisory] When an error appears, fix it before adding anything new.
- [advisory] No jargon walls. Explain every term the first time it appears (explanations via /osp-why).

## Stop criteria (Stop Ladder)

- [advisory] Before any extra work, pass the four questions: Did the user ask for it? / Does the result fail without it? / Is there reachable evidence it is needed? / Will acceptance fail if skipped? All four "no" → report, don't implement.
- [advisory] Fewer files is not the goal — the minimal correct result is.
- [hook-driven] Declaring a task done requires every completion criterion in `.osp/plan.md` checked (in ARMED mode the Stop hook bounces unfinished work back).

## Native capability handoff

- [advisory] OSP governs process, not domain knowledge. For domain work (references, NVIDIA, browser, deployment, design, docs, security), hand off to the available skill/plugin/MCP and record the result as evidence.

## Boundaries (machine-enforced by hooks in ARMED mode)

- [hook-driven] Unrequested hash/checksum operations get challenged (OSP_UNREQUESTED_HASH).
- [hook-driven] Dependency-manifest edits get challenged (OSP_DEPS_NEED_APPROVAL).
- [hook-driven] Writes outside the contract `files` boundary get denied (OSP_OUT_OF_SCOPE).
- For what a block means and how to resolve it, run /osp-why.
