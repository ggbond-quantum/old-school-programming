# Spec: In-place managed reinstall with sibling backup

- Date: 2026-11-01
- Status: satisfied
- Size: T-medium
- Board: K22
- Tech refs: TRD docs/trd/archive/2026-10-27-role-management-system/conventions.md
- ADR: docs/adr/2026-11-01-in-place-managed-reinstall-with-backup.md

## Background

Windows can deny the install-root rename used by the previous staged-tree reinstall. Replace that publication strategy with an in-place managed upgrade backed by a same-volume sibling workspace. Preserve all non-managed data and the existing port, and make failure recovery observable through regression tests.

## Acceptance criteria

- [x] C1 Regression tests prove reinstall never renames the install root; an existing tree is backed up beneath a same-parent `.osp-install-*` workspace before managed mutation.
- [x] C2 Reinstall removes obsolete managed files, copies the new payload, and preserves `projects.json`, non-managed user files, and a custom port unless explicitly replaced.
- [x] C3 After payload copying, reinstall runs `uv venv --clear` against the real install root and installs only the new vendored packages, shims, fallback tools, and runtime metadata.
- [x] C4 Injected copy or environment-creation failures restore the previous managed and non-managed files; success or successful recovery removes the temporary workspace.
- [x] C5 `python scripts/build_installer.py` produces `build/osp-setup.exe`, and an isolated executable reinstall demonstrates the same upgrade behavior without touching the real `D:\Software\OSP`.

## Write-back check

- [x] ADR records the root-rename failure and the approved in-place backup/recovery decision.
- [x] TRD installer conventions and architecture describe in-place managed upgrades rather than atomic root replacement.
- [x] Project structure is unchanged; no digest refresh is needed unless implementation changes the layout.
- [x] All criteria have evidence; K22 is ready for the main agent to move to done through the board gate.
