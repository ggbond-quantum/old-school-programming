# Reinstall Payload Overwrite — Review Handoff

**Date:** 2026-10-31  
**Reviewed branch:** `master`  
**Target commit:** `771cc2569d9058bf3872bb24eb401134a7908276` (`fix: overwrite payload on reinstall`)  
**Base:** `origin/master` at `44b5f8e3844773fc07758b55ebe4d0f5cc43cad7`  
**Comparison:** merge-base  
**Native review report:** `review-8a4c400f-0c63-4075-b3ab-9451c851c5f3`

## 1. Scope

The committed branch diff contains two files:

- `scripts/osp_setup.py`: one production-code change.
- `tests/test_osp_setup.py`: one new regression test.

Uncommitted workspace changes were excluded from this branch review.

## 2. What Changed

`install()` now calls `copy_payload(payload, install_root, force=True)` at `scripts/osp_setup.py:388`. Previously, the default `force=False` caused existing payload files to be skipped during reinstall.

The new test at `tests/test_osp_setup.py:180-196` installs version 1.0.0, changes a server marker in the source payload, installs version 2.0.0, and verifies that:

- the installed server marker is overwritten with the new content; and
- the existing `projects.json` registry is preserved.

The intended behavior is therefore a payload refresh without deleting registered projects. The implementation achieves the basic overwrite case, but the review found four remaining update-correctness risks.

## 3. Findings

| ID | Severity | Confidence | Location | Finding |
| --- | --- | --- | --- | --- |
| 1 | Major | 2/2 | `scripts/osp_setup.py:388` | A failed reinstall can leave a partially overwritten installation. |
| 2 | Major | 2/2 | `scripts/osp_setup.py:388` | Reinstall updates `payload/vendor` but retains old packages in the existing virtual environment. |
| 3 | Major | 2/2 | `scripts/osp_setup.py:388` | Reinstall updates bundled executables but retains old `bin/node.exe` and `bin/uv.exe`. |
| 4 | Minor | 2/2 | `scripts/osp_setup.py:388` | Files removed from the new payload remain in the existing installation. |

Both independent validators confirmed every finding at the listed severity.

### 1. Failed reinstalls are not atomic

`copy_payload()` validates and copies each asset in the same loop (`scripts/osp_setup.py:265-273`). `_copy_file()` writes directly to the real destination with `shutil.copy2()` (`scripts/osp_setup.py:231-236`). `runtime.json` is not updated until `scripts/osp_setup.py:403-405`.

If a later asset is missing or a later copy fails, earlier files remain overwritten and there is no rollback.

**Confirmed reproduction:** after installing v1, the source server marker was changed to v2 and the source `cli` directory was removed. Reinstall raised `SetupError`, but the installed server marker was already v2 while `runtime.json` still reported 1.0.0.

**Recommended repair constraint:** preflight all payload assets and build into a temporary directory before atomically switching the installation, or provide rollback. Add a failure-injection test proving that a failed reinstall leaves the original files and metadata unchanged.

### 2. Existing virtual-environment dependencies stay stale

`create_venv()` returns immediately when the interpreter already exists (`scripts/osp_setup.py:277-282`). `vendor_packages()` then calls `_copy_tree()` with `force=False` (`scripts/osp_setup.py:317-327`), so existing files in `.venv/site-packages` are skipped.

The forced payload copy therefore updates `payload/vendor` without updating the dependencies that the runtime actually loads.

**Confirmed reproduction:** after changing the vendored `fastapi/__init__.py` from v1 to v2 and reinstalling, the payload was updated but the copy inside `.venv` remained v1.

**Recommended repair constraint:** either overwrite vendored packages in the existing environment or recreate the environment during reinstall. Add a regression test that changes an already-installed vendored file and verifies the runtime-visible copy.

### 3. Existing `bin` executables stay stale

`_copy_fallbacks()` skips `bin/node.exe` and `bin/uv.exe` whenever those targets already exist (`scripts/osp_setup.py:354-370`). The CLI resolves delegated commands to `INSTALL_ROOT/bin/node.exe` (`cli/osp.py:79-83`).

As a result, updating the nested payload does not update the Node executable used by delegated CLI commands.

**Confirmed reproduction:** after changing the bundled `node.exe` from v1 to v2 and reinstalling, `bin/node.exe` remained v1.

**Recommended repair constraint:** synchronize the `bin` fallbacks with the updated payload, or invoke the updated payload executables directly. Account for Windows file locking and add assertions covering executable replacement.

### 4. Overlay copying retains deleted payload files

`_copy_tree()` only traverses files present in the source (`scripts/osp_setup.py:239-247`). It never reconciles or deletes destination-only files.

**Confirmed reproduction:** a server file present in v1 but deleted from the v2 source remained in the installation after reinstall.

**Recommended repair constraint:** reconcile managed payload directories against the source or replace them from a clean staging tree, while explicitly preserving user data such as `projects.json`. Add a regression test for a file deleted between versions.

## 4. Verification Record

A temporary-directory Python probe exercised the `skip_venv=True` install path and produced these results:

```text
payload marker after v2 reinstall:       v2
.venv fastapi after v2 reinstall:        v1
bin/node.exe after v2 reinstall:         v1
obsolete payload file after reinstall:   present
server marker after failed reinstall:    v2
runtime version after failed reinstall:  1.0.0
```

The repository test command was attempted:

```powershell
python -m pytest tests/test_osp_setup.py -q -p no:cacheprovider
```

The suite did not run because the active Python environment reported `No module named pytest`. No dependencies were installed during the review. No real installer-package, running-server, or locked-file end-to-end verification was performed.

## 5. Suggested Handoff Order

1. Define the reinstall consistency strategy first: staging plus atomic replacement or rollback.
2. Apply that strategy to derived runtime state, including `.venv` packages and `bin` executables.
3. Reconcile deleted payload files without deleting project registries or other user data.
4. Extend `tests/test_osp_setup.py` with failure, dependency-update, executable-update, and deletion cases.
5. Run the full installer suite in an environment with the project's test dependencies available, then validate a real Windows reinstall over an existing installation.
