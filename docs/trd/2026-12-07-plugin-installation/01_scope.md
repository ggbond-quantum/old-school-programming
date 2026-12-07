# 01 Scope

## Context

Root is one bundle: `skills/`, `scripts/`, `templates/`, manifests share one version; sources are `scripts/version.py`, `pyproject.toml`, optional root `VERSION`. Host installers use native scopes. No marketplace, no per-skill split, no migration. Stdlib Python; no server, database, console, CLI. The installer does not seed roles.

## Spec traceability

Normative: parent Spec, proposed ADR. Supporting (gitignored): grill note D1–D12. Traces: bundle/version (01, 05, 13); scopes (05, 11); OSP_ROOT (05, 06); hooks (06, 07); precedence (04); legacy (04, 07); tests (10).

## Constraints

- No hook, gate, role, or worklog semantics.
- PowerShell 5, Git Bash; other hosts config-level.
