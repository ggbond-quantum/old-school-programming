# Handoff: OSP 安装/覆盖问题排查（2026-10-30）

## 结论摘要

| 问题 | 状态 | 结论 |
|---|---|---|
| 重复安装不覆盖旧运行时代码 | **已修复并验证** | `copy_payload()` 默认 `force=False` 导致已有文件被跳过；已在安装主流程改为 `force=True`，并补 RED→GREEN 回归测试 |
| `hooks.json` 备份 `PermissionError` | **未修复，已确认非安装器逻辑导致** | 同一写入方式单独执行可成功，只有安装器进程连续写入时被拒；`os.replace` 原子替换与新建临时文件同样被拒；裁定为外部文件保护（联想/Huorong 安全软件）拦截，非源码缺陷 |

因此：请在本地安全软件中放行 `D:\Software\OSP\bin\osp.cmd`、其 Python 解释器，以及项目目录的写入，再执行安装。不要为了绕过该错误修改安装器（例如跳过备份、加重试、静默忽略），那会削弱数据保护且无法真正解决。

---

## 一、已修复：重复安装不覆盖

### 根因

`scripts/osp_setup.py` 的 `install()` 调用 `copy_payload(payload, install_root)`，`copy_payload` 的 `force` 参数默认为 `False`；`_copy_file()` 在目标已存在且 `force=False` 时直接返回。于是 `D:\Software\OSP` 已有旧运行时的情况下，重装只更新 `runtime.json`，payload 代码保持旧版。

### 修改（最小改动，一行）

```diff
-    files = copy_payload(payload, install_root)
+    files = copy_payload(payload, install_root, force=True)
```

- 影响范围：仅 payload 资产目录（`server`、`console/dist`、`skills`、`roles`、`rules`、`templates`、`scripts`、`cli`、`payload`）被覆盖。
- 保留项：`projects.json` 由 `write_runtime_files()` 单独处理，只在缺失时创建，重装不会清空项目注册表；`.venv` 也仍然复用。
- 位置：[osp_setup.py](file:///e:/Projects/old-school-programming/scripts/osp_setup.py#L388)

### RED → GREEN 证据

新增测试：`tests/test_osp_setup.py::test_reinstall_overwrites_payload_and_keeps_project_registry`

先 RED（未改源码）：

```
assert 'server' == 'updated'   # 仍读旧内容
1 failed
```

改源码后 GREEN：

```
1 passed
```

回归范围：

```
tests/test_osp_setup.py           17 passed
tests/test_install.py
tests/test_osp_cli.py
tests/test_osp_package.py         32 passed（三文件合计）
```

---

## 二、未解决：hooks 备份 `PermissionError`

### 稳定复现命令

```powershell
& 'D:\Software\OSP\bin\osp.cmd' install 'E:\Projects\jianzi'
```

输出（退出码 1）：

```
File "D:\Software\OSP\scripts\osp_install.py", line 524, in install
    shutil.copy2(target_hooks, backup)
File "D:\Software\OSP\payload\python\Lib\shutil.py", line 262, in copyfile
    with open(dst, 'wb') as fdst:
PermissionError: [Errno 13] Permission denied:
' E:\Projects\jianzi\.trae\hooks.json.bak-20261030-221321'
```

同一次运行只有备份这一步失败；`jianzi/.trae/hooks.json` 本身完好未被修改，插件安装（第 7 步）因此从未执行。

### 已排除的原因

| 假设 | 实验 | 结果 |
|---|---|---|
| 备份文件名/路径特殊 | 直接 `shutil.copy2` 到同样的 `hooks.json.bak-*` 名称 | 成功 |
| 目标文件只读或 ACL 拒绝 | `Get-Item` / `Get-Acl` | 非只读；`Authenticated Users` 有 Modify |
| 目录不可写 | 在 `.trae`、`.osp` 各写 10 个备份名；engineer 子代理 200 次 | 全部成功 |
| 先前写入 `runtime.json` 触发 | 精确原地重写 `runtime.json` 再备份，与对照组交替 4 次 | 全部成功 |
| `mkdir(exist_ok=True)` 影响 | root / parent 分别 `mkdir` 后再复制 | 全部成功 |
| 直接写 vs 原子替换 | 安装器失败点改为临时文件 + `os.replace` | **仍然失败**，且失败点前移到 `console/dist/api.js`；连临时文件 `open(dst,'wb')` 与 `unlink` 都被拒 |
| 旧 role server 占用 | 停止 PID 628/32492 后重跑 `osp-setup.exe` 与 `osp install` | 依旧失败 |
| 沙盒限制 | 所有关键实验均 `dangerouslyDisableSandbox: true` | 依旧失败 |

关键反证：同样的复制操作由独立进程执行 200 次全部成功，而在安装器进程内连续写入时随机某个文件被拒；失败点每次不同（`server/__main__.py`、`console/dist/api.js`、`hooks.json.bak-*`）。

### 外部环境证据

- `root\SecurityCenter2` 检测到两个防病毒产品：**Lenovo Anti-Virus powered by Huorong Security**、Windows Defender。
- 失败特征是“已有文件或新建文件在同一进程内被间歇性拒绝写入”，符合文件保护/过滤驱动的行为，而非确定性代码路径问题。
- `Get-MpPreference` 调用失败（`0x800106ba`），未能读取 Defender Controlled Folder Access 状态；但第三个防病毒产品已足以解释该现象。

### 为什么没有改源码

在没有可稳定复现的源码触发条件前，任何“修复”都只能是对症状的掩盖：

- 跳过备份 → 丢用户 hooks 的恢复点；
- 加重试循环 → 只是把外部拦截变成更慢的失败；
- 静默忽略 → 违背“hook 校验不通过就大声失败”的既有约定。

因此按 systematic-debugging 的规则停在根因边界内，不写入生产代码。

### 附带发现（另一个真实缺陷，未修复）

`build/osp-setup.exe --silent --dir D:\Software\OSP --json` 在窗口化模式下返回 **退出码 0 但无任何输出**，且部署文件时间戳未变化（`scripts/osp_setup.py` 仍是 20:44 版本）。也就是说：

- PyInstaller `--windowed` 的运行时钩子把 `sys.stdout` 指向 `os.devnull`，静默模式的 JSON 报告被丢弃；
- 失败与成功对调用方不可区分，这对安装器是真实缺陷，但本次未修改，因为主要阻断点仍是上面的外部写保护。

---

## 三、当前工作区状态

```
M scripts/osp_setup.py        # force=True 一行
M tests/test_osp_setup.py     # 新增 1 个回归测试
M .osp/plan.md                # 会话清单
M .osp/contract.json          # 本轮之前已存在
M .osp/kanban.md              # K19 看板行
?? .osp/roles/                # 本轮之前已存在
?? package-lock.json          # 本轮之前已存在
```

- 未执行任何 `git add` / `commit` / `push` / `reset` / `checkout`。
- `D:\Software\OSP` 仍是旧 payload（除 `runtime.json`）；插件注册表仍只有 `0.1.2`。
- `E:\Projects\jianzi\.trae\hooks.json` 与 `.osp/install.json` 未被改动。
- role server 已停止（`osp stop` 成功）。

---

## 四、建议的下一步

1. **用户侧（推荐先做）**：在“联想电脑管家 / Huorong”中把下列路径加入信任或关闭对它们的实时写入拦截，然后重新执行：
   - `D:\Software\OSP`（运行时目录）
   - `D:\Software\OSP\payload\python\python.exe`
   - `E:\Projects\jianzi`（目标项目目录）

2. 放行后按顺序验证：

   ```powershell
   & 'E:\Projects\old-school-programming\build\osp-setup.exe' --silent --dir 'D:\Software\OSP' --json   # 覆盖运行时
   & 'D:\Software\OSP\bin\osp.cmd' status                                                              # 端口与项目数
   & 'D:\Software\OSP\bin\osp.cmd' install 'E:\Projects\jianzi'                                         # hooks + 插件
   ```

   成功判据：`.osp/install.json` 出现 `version: 0.1.3`、`agent_plugin.path` 指向 `%USERPROFILE%\.trae-cn\plugins\local\old-school-programming\0.1.3`、`hook_verify.ok == true`；`jianzi/.trae/hooks.json` 中原有事件与用户条目仍在，且只新增一个 `hooks.json.bak-*`。

3. 若安全软件放行后仍然失败，再回到源码，届时需要的新证据是：失败瞬间的 `Process Monitor` 记录（哪个进程、哪个过滤驱动返回 `STATUS_ACCESS_DENIED`），可据此定位是安全软件还是其他机制。

4. 独立于本阻断项，建议后续单独开一个 BUG：窗口化 `osp-setup.exe` 的 `--silent` 模式应当写出报告并返回真实退出码，否则自动化调用无法判断安装结果。
