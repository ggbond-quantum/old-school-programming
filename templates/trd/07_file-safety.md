<!--
Purpose: protect files when this change can touch anything outside the
repository. This project has a destructive-accident history, so this chapter
is MANDATORY whenever files outside the repo can be touched.
Write: concrete, checkable rules — what may never be deleted, the literal
allowed paths, and the sandbox boundary.
Tier: [optional] — skip only when the change provably touches no file outside
the repository tree.
-->

# 07 File safety

## Deletion protection

- <What may never be deleted or overwritten, and the check that prevents it>

## Paths

- Literal absolute paths only: <the allowed paths, written out in full>
- No `$HOME`-style variables, no `~` expansion, no guessed paths

## Sandbox boundary

- <Which directories the change may read and write, and what happens on
  violation>
