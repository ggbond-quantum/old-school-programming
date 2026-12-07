# 09 Observability

- **Receipt:** `--json` reports scope, agents, hooks, git_hooks, managed_files, skips, legacy findings.
- **`install.json`:** receipt read by `/osp-init`, uninstall; missing files reported, not recreated.
- **`hook-errors.log`:** adapter failures, payload errors; maintainer triages.
- **Version warning:** observed drift `.osp/install.json`/`.osp/config.json` = 0.2.1 vs `scripts/version.py` = 0.3.1; AM records it.
