# 04 Behavior

## Rules

| Requirement | Rule | Failure behavior |
|---|---|---|
| Install | `--scope` selects scope | abort |
| Precedence | Project beats user | project wins |
| Scopes | `project` refused on user-only hosts; `user` works everywhere | refuse; no emulation |
| `--user-hooks` | User scope only; no-op without `.osp/config.json` | exit 0 |
| Update | Re-run; refresh receipt | backup first |
| Uninstall | Remove `managed_files` | list leftovers |
| Legacy | Report paths | no deletion |
| Roles | No seeding; no role packages | skip, notice |

## Failure behavior

Installer aborts; hooks exit 0; only Stop blocks in ARMED.
