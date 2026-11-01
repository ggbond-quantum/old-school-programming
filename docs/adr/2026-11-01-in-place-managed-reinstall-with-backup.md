# ADR: In-place managed reinstall with sibling backup

- Date: 2026-11-01
- Status: accepted
- Supersedes: 2026-10-31-managed-clean-install-and-post-copy-uv-venv

## Context

The previous staged-tree design failed on the user's Windows installation with `[WinError 5] 拒绝访问: 'D:\Software\OSP' -> 'D:\Software\.osp-install-3vyjdk32\previous'` when `scripts/osp_setup.py` renamed the install root. Clean isolated installs succeeded and no real occupying process was identified; the user declined further rename probes on the real directory. The approved replacement must not rename the install root, must preserve `projects.json`, project/user data and a custom port, and must support recovery after an in-place failure.

## Decision

Back up the existing installation into a same-volume sibling `.osp-install-*` workspace, remove only installer-managed assets inside the existing root, copy the new payload there, and run `uv venv --clear` in that root before installing new vendored packages and metadata. On failure restore the prior tree from the backup; remove the workspace after success or successful recovery, and never rename the install root itself.

## Alternatives considered

- Keep staged-tree atomic root replacement — rejected: the demonstrated Windows root rename is blocked.
- Overlay the new payload without managed cleanup — rejected: obsolete runtime files and packages survive.
- Delete the entire install root before copying — rejected: project registries and non-managed user data must survive.

## Consequences

- Positive: avoids the failing root rename while retaining clean managed upgrades, custom settings, and rollback.
- Negative / costs: publication is not atomic during installation; a same-volume backup costs disk space and rollback must cover every mutating step.
- Follow-ups completed: regression tests and an isolated executable reinstall verify the new Spec, and the installer TRD records the in-place backup/recovery contract; K22 remains subject to the board gate.
