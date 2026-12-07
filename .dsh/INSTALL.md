# DeepSeek Harness (DSH) install

DSH discovers Agent Skills from:

- project: `<project>/.agents/skills/<name>/SKILL.md`
- user: `~/.agents/skills/<name>/SKILL.md` (shared with Codex CLI)

OSP ships Agent Skills, not a Cordis/npm plugin. Use the skill directories;
`dsh plugin --profile web add ...` installs Cordis/npm plugins and is not the
install path for this Python bundle.

## Project install (recommended)

Keep `scripts/` and `templates/` in the project root so the skills can resolve
them, and link the skill directories into `.agents/skills`.

PowerShell:

```powershell
$osp = 'E:\Projects\old-school-programming'
$project = 'E:\Projects\my-app'
Copy-Item -Recurse -Force "$osp\scripts", "$osp\templates" $project
New-Item -ItemType Directory -Force "$project\.agents\skills" | Out-Null
Get-ChildItem "$osp\skills" -Directory | ForEach-Object {
    New-Item -ItemType Junction -Path "$project\.agents\skills\$($_.Name)" -Target $_.FullName
}
Set-Location $project
python scripts\osp_init.py --target .
```

POSIX:

```bash
OSP=/path/to/old-school-programming
PROJECT=/path/to/project
cp -r "$OSP/scripts" "$OSP/templates" "$PROJECT/"
mkdir -p "$PROJECT/.agents/skills"
for d in "$OSP"/skills/*/; do
  ln -s "$d" "$PROJECT/.agents/skills/$(basename "$d")"
done
cd "$PROJECT" && python scripts/osp_init.py --target .
```

Open the project in DSH and run `/osp-init`. The skill picker should list
`osp-init`, `osp-status`, `osp-why`, and the rest of the bundle.

## User install

```bash
mkdir -p ~/.agents/skills
for d in "$OSP"/skills/*/; do
  ln -s "$d" ~/.agents/skills/$(basename "$d")
done
```

User-level install makes the skills available in every DSH project. Because DSH
does not run OSP's SessionStart hook, set `OSP_ROOT` to the OSP checkout path
when launching DSH, or use the `osp_root` value recorded by `/osp-init`, so
`scripts/...` and `templates/...` resolve against the bundle. Project-level
install avoids this by keeping `scripts/` and `templates/` in the project root.

## Verify

- `<project>/.agents/skills/osp-init/SKILL.md` exists.
- `/osp-init` runs and writes `.osp/install.json`.
- `git status` shows only the generated `.agents/skills/` entries you chose to
  ignore.
