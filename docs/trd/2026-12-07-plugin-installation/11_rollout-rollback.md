# 11 Rollout and rollback

- **Rollout/update:** bump `scripts/version.py`, `pyproject.toml`, `uv.lock`, SAD, manifests; dry-run, project here, user on Trae CN.
- **Migration:** detect Trae/Claude copies; user-only hosts migrate to user scope, no project-level fallback.
- **Rollback:** reinstall the previous version, restore backup; `--uninstall` removes only managed entries; nothing deletes automatically.
- **Monitoring:** first installs on Trae CN, Claude; friction.
