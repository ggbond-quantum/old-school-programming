# 10 Test strategy

- **RED:** golden manifests per host; adapter normalization; foreign-cwd `OSP_ROOT` running `osp_attention.py status`; user-scope no-op without `.osp/config.json`; duplicate-hook and no-role-seeding tests; user-only host rejects `--scope project`. All fail first.
- **GREEN:** `.venv/Scripts/python -m pytest -q` passes.
- **Smoke:** Trae CN install/update/uninstall; others labelled config-level.
- **Regression:** install, package, hook, state, version tests; docs index check; `osp_sad_check.py`.
