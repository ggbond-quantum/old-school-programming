# 08 NFR

| Requirement | Target, verification |
|---|---|
| Idempotence | rerun writes nothing; diff |
| Paths | no hardcoded paths; OSP_ROOT-anchored paths allowed; grep test |
| Speed | ≤ 5 s warm; timed test |
| Dependencies | 0 non-stdlib; audit |
| Network | 0 calls; review |
| Platforms | PowerShell 5, Git Bash; Trae smoke |
