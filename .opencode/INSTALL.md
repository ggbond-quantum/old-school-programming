# Installing OSP for OpenCode

OpenCode reads Agent Skills from `.agents/skills/` (project) or
`~/.config/opencode/skills/` (user). The OSP bundle must also be available at a
stable path so `scripts/` and `templates/` resolve through `OSP_ROOT`.

1. Clone this repository to a stable path (the bundle).
2. Link or copy `skills/*` into `.agents/skills/` (project) or
   `~/.config/opencode/skills/` (user).
3. Run `/osp-init` in the project to record `OSP_ROOT` and build `.osp/` state.
4. The SessionStart injection reports `OSP_ROOT`; resolve `scripts/...` and
   `templates/...` against it.

OpenCode uses its own plugin model, so OSP does not ship a JavaScript plugin;
skills are installed through the bundle. Project and user scope are both
supported by the skill directories above.
