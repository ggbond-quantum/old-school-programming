# ADR: Managed clean install and post-copy `uv venv`

- Date: 2026-10-31
- Status: accepted

## Context

Overlay reinstalls left payload files, vendored packages, and fallback tools
from older releases in place. In-place mutation also allowed a failed reinstall
to leave a mixture of old and new runtime code. The approved boundary permits
cleanup of installer-managed legacy files before the new payload is copied, but
requires project and user data to survive and environment creation to happen
after the file-copy phase.

## Decision

1. **Clean only managed assets in a staged tree.** Reinstall clones the existing
   installation into a sibling staging directory, then removes only the managed
   payload assets before copying the new version. `projects.json`, project roots,
   and non-managed user files are not cleanup targets. An existing custom port is
   retained unless the user explicitly supplies a replacement.
2. **Create the environment after copying files.** The payload copy operation
   does not create a virtual environment. After the new files are present in the
   staged tree, the installer runs `uv venv --clear` with the bundled Python and
   then copies the new vendored packages. GUI and silent installation share this
   path; installer-driven project wiring reuses the resulting runtime and does
   not create a second environment.
3. **Refresh managed tools and publish atomically.** Reinstall replaces the
   managed `bin/node.exe` and `bin/uv.exe` fallbacks from the new payload, then
   writes the shims and runtime metadata. The staged tree replaces the live tree
   only after these steps succeed. A failure before completion restores the
   previous installation rather than exposing a partially upgraded runtime.

## Alternatives considered

- Overlay the new payload and reuse `.venv` — rejected because removed payload
  files and packages survive and tools can remain stale.
- Create or update `.venv` during payload copying — rejected because it mixes
  file deployment with environment mutation and obscures rollback boundaries.
- Delete the whole install root before reinstall — rejected because the registry
  and non-managed user data must survive.

## Consequences

Reinstalls are offline and coherent: obsolete managed files and stale packages
do not survive, managed Node/uv fallbacks match the payload, and a failed attempt
leaves the prior installation usable. The cost is temporary sibling-directory
disk space and a strict requirement that cleanup remain limited to managed
assets.
