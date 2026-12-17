# OSP UI Design Frontier

## Purpose

Treat every UI design detail as a problem detail: brainstorm it, grill it with
the client, and repeat it back before it enters the Spec.

## When / When not

Use when the request has a user-visible surface (web, desktop, phone, game UI)
or needs game-engine operation, game-asset management, or 3D modeling. Not for
requests with no visible or interactive surface; not for code or architecture
choices.

## Ownership

- The PM owns every UI design detail; there is no separate UI design role.
- The frontier runs inside the same problem-definition rounds as the six
  dimensions: same four-question round limit, same tier grill caps.
- Confirmed details land in the Spec `## UI design` section; nothing is
  recorded there before client confirmation.

## The UI frontier dimensions

| Dimension | Ask the client (plain language) | Infer first | Record |
|---|---|---|---|
| Screens and states | What screens or views exist? What does each show in loading, empty, normal, and error states? | Screen list, entry and exit points, required states per screen | Screen list with state names |
| Interaction and feedback | What does the user do on each screen? What feedback appears, and how does the user undo or recover in one step? | Primary action, feedback, transition, revert path | Flow steps and revert path per action |
| Visual direction | What should it feel like? Any brand, style, color, or density constraints? | Existing product style, references in the repository, one recommended direction | Direction, constraints, `[ASSUMPTION]` where unknown |
| Accessibility and input | Keyboard, pointer, touch, or gamepad? Any size, contrast, or screen-reader needs? | Platform defaults and existing accessibility rules | Required inputs and accessibility acceptance |
| Engine, assets, and 3D | Which engine or platform? Which assets are reused or new? What is the polygon, texture, memory, or frame budget? | Existing engine and asset inventory, cited `file:line`; one recommended budget | Asset list, engine touchpoints, measurable budget |
| UI acceptance evidence | What visible result or measurement proves it works? Which failure scene must be shown? | One scenario per key state plus one failure scene | Named evidence per acceptance criterion |

## Procedure

1. Extend the six-dimension draft with the UI frontier above; mark each item
   evidence, needs the client, or `N/A` with a reason.
2. Merge UI questions into the normal grill rounds; never open a second
   question channel or exceed four questions per round.
3. In the repeat, show the main UI path and one boundary or failure state as
   the person sees them; a wrong visual, interaction, or budget detail returns
   to the grill by name.
4. After confirmation, write the Spec `## UI design` section: screens and
   states, interactions and revert paths, visual direction, accessibility,
   engine/asset budgets, and acceptance evidence. Open questions keep owners.

## Boundaries

- No code, architecture, or algorithm decision; those stay with the PM's
  design dispatch and the engineer.
- No invented visual detail, asset count, or performance number; tag unknown
  items `[ASSUMPTION]` with a revisit condition.
- No UI detail written to the Spec before the repeat is confirmed; no
  separate UI design document type.
