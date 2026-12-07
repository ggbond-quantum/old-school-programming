# 14 Review checklist

- **Traceability:** Spec criteria map to chapters.
- **Version:** `scripts/version.py`, `pyproject.toml` agree; nothing moved.
- **Path:** SessionStart defines OSP_ROOT; skills keep references; `/osp-init` validates; foreign-cwd test passes.
- **Hooks:** plugin-native or installer; duplicate detection.
- **Scopes:** user-only hosts documented; no synthetic project install.
- **Roles:** no role seeding.
- **Safety:** legacy deletion explicit; user-home gated.
- **Delivery:** tests, rollback.
