# Plan: Agent option and version command

- Date: 2026-11-01
- Status: done
- Related: docs/specs/2026-11-01-agent-option-and-version-command.md

## Goal

Expose the unified OSP 0.2.0 version through the installed CLI while preserving the existing Trae-only agent installation contract.

## Scope

- In: regression coverage for `osp install <project> --agent trae`; `osp version`; unified 0.2.0 version surfaces; CLI documentation and installer verification.
- Out: codex/dsh/claude/pi implementations, a speculative generic adapter layer, `osp --version`, and replacements for Trae-native programming, skills, hooks, or sub-agent capabilities.

## Steps

1. Add failing CLI and version-source tests — evidence of done: the new version assertions fail before implementation while existing Trae coverage remains valid.
2. Implement the minimal version command and update unified version sources — evidence of done: focused tests and the full suite pass.
3. Update installer/CLI documentation, build the installer, and verify the packaged command in isolation — evidence of done: `osp version` prints exactly `OSP 0.2.0` without requiring the role server.

## Completion criteria

- [x] C1 Existing default and explicit Trae install syntax remains unchanged, and unsupported agents still exit 2 with `available: trae`.
- [x] C2 `osp version` exits 0 without a running server, prints exactly `OSP 0.2.0`, and appears in CLI help; `osp --version` is not added.
- [x] C3 Project, server, shipped constant, installer, runtime metadata, and Trae plugin package surfaces consistently use version 0.2.0.
- [x] C4 Focused and full tests pass, and a rebuilt installer demonstrates the version command in an isolated runtime.

## Risks

- Version drift across packaged surfaces → retain the single-source fallback and verify all surfaces with tests.
- Premature multi-agent abstraction → keep the current validated agent seam and reject unsupported names explicitly.

## Refs

- Spec: docs/specs/2026-11-01-agent-option-and-version-command.md
- ADR: none; the change preserves the existing `--agent` / `install.json.agent` seam and adds no new architecture.
- Structure: unchanged; no `osp_init` or digest refresh is required.
