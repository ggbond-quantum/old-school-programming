"""Plugin package (plugin refactor C1/C2/C3): manifests, payload, converted skills."""

import json
from pathlib import Path

import pytest

from scripts import osp_package
from scripts.version import VERSION

REPO = Path(__file__).resolve().parents[1]

CONVERTED = (
    "osp-arm",
    "osp-board",
    "osp-doc-review",
    "osp-init",
    "osp-status",
    "osp-why",
)


def frontmatter(path):
    """Parse the small ``---`` block the Agent Skills format uses."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    assert lines[0].strip() == "---"
    fields = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip().strip("'")
    return fields


def build(out):
    return osp_package.main(["--out", str(out)], repo=REPO)


def test_package_builds_both_manifests_and_the_full_payload(tmp_path):
    out = tmp_path / "plugin"
    assert build(out) == 0

    trae = json.loads((out / ".trae-plugin" / "plugin.json").read_text(encoding="utf-8"))
    claude = json.loads(
        (out / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
    )

    for manifest in (trae, claude):
        assert manifest["name"] == "old-school-programming"
        assert manifest["version"] == VERSION
        assert manifest["description"]
        assert manifest["author"] == {"name": "OSP"}
        assert manifest["keywords"]
        assert manifest["skills"] == "./skills/"

    interface = trae["interface"]
    assert interface["displayName"] == "Old-School Programming"
    assert interface["developerName"] == "OSP"
    assert interface["category"] == "Developer Tools"
    assert interface["capabilities"] == ["Interactive", "Read", "Write"]
    assert interface["brandColor"] == "#2563EB"
    assert interface["screenshots"] == []
    assert interface["composerIcon"] == "./assets/osp.svg"
    assert interface["logo"] == "./assets/osp.svg"
    assert len(interface["defaultPrompt"]) == 3

    assert (out / "AGENTS.md").is_file()
    assert (out / "README.md").is_file()
    assert (out / "assets" / "osp.svg").is_file()
    for name in ("skills", "roles", "templates", "rules", "scripts"):
        assert (out / name).is_dir(), name
    hooks = json.loads((out / "hooks" / "trae-hooks.json").read_text(encoding="utf-8"))
    assert all(
        "scripts/osp_hook.py" in hook.get("command", "")
        for groups in hooks["hooks"].values()
        for group in groups
        for hook in group.get("hooks", [])
    )

    source = sum(
        1 for item in (REPO / "skills").iterdir() if (item / "SKILL.md").is_file()
    )
    packaged = sum(
        1 for item in (out / "skills").iterdir() if (item / "SKILL.md").is_file()
    )
    assert packaged == source


def test_package_excludes_role_worklogs(tmp_path):
    out = tmp_path / "plugin"
    assert build(out) == 0

    assert (out / "roles").is_dir()
    assert not list((out / "roles").rglob("worklog.jsonl"))
    assert not list((out / "roles").rglob("worklog.lock"))


def test_converted_skills_keep_name_and_description_and_commands_are_gone():
    for name in CONVERTED:
        skill = REPO / "skills" / name / "SKILL.md"
        assert skill.is_file(), name
        fields = frontmatter(skill)
        assert set(fields) == {"name", "description"}
        assert fields.get("name") == name
        assert fields.get("description")

    assert not (REPO / "commands").exists()


@pytest.mark.parametrize("output_name", ["repo", "ancestor", "skills", "skills/nested"])
def test_build_rejects_unsafe_output_before_recursive_delete(
    tmp_path, monkeypatch, output_name
):
    repo = tmp_path / "repo"
    repo.mkdir()
    for name in osp_package.PAYLOAD_DIRS:
        (repo / name).mkdir()
    if output_name == "ancestor":
        out = tmp_path
    elif output_name == "repo":
        out = repo
    else:
        out = repo / output_name
    out.mkdir(exist_ok=True)
    deleted = []
    monkeypatch.setattr(osp_package.shutil, "rmtree", deleted.append)

    with pytest.raises(osp_package.PackageError):
        osp_package.build(out, repo=repo)

    assert deleted == []


@pytest.mark.parametrize(
    "version",
    [
        ".",
        "..",
        "",
        "../escape",
        "nested/1.0.0",
        r"nested\1.0.0",
        r"C:\escape",
        r"\\server\share\escape",
        str(Path("/absolute")),
    ],
)
def test_install_rejects_unsafe_versions_before_delete_or_copy(
    tmp_path, monkeypatch, version
):
    package_dir = tmp_path / "package"
    package_dir.mkdir()
    deleted = []
    copied = []
    monkeypatch.setattr(osp_package.shutil, "rmtree", deleted.append)
    monkeypatch.setattr(osp_package.shutil, "copytree", copied.append)

    with pytest.raises(osp_package.PackageError, match="single path component"):
        osp_package.install(package_dir, tmp_path / "registry", version=version)

    assert deleted == []
    assert copied == []


def test_install_defaults_to_the_home_plugin_registry(tmp_path, monkeypatch):
    monkeypatch.delenv("USERPROFILE", raising=False)
    home = tmp_path / "home"
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: home))
    out = tmp_path / "plugin"

    assert osp_package.main(["--out", str(out), "--install"], repo=REPO) == 0

    target = (
        home / ".trae-cn" / "plugins" / "local" / "old-school-programming" / VERSION
    )
    assert (target / ".trae-plugin" / "plugin.json").is_file()
    success = json.loads((target / ".success").read_text(encoding="utf-8"))
    assert success["version"] == VERSION


def test_install_reports_home_resolution_failure(tmp_path, monkeypatch, capsys):
    def fail_home(cls):
        raise RuntimeError("home unavailable")

    monkeypatch.delenv("USERPROFILE", raising=False)
    monkeypatch.setattr(Path, "home", classmethod(fail_home))
    out = tmp_path / "plugin"

    assert osp_package.main(["--out", str(out), "--install"], repo=REPO) == 1

    assert "home" in capsys.readouterr().err


def test_install_copies_the_package_and_writes_success(tmp_path):
    out = tmp_path / "plugin"
    assert build(out) == 0
    root = tmp_path / "local"
    assert (
        osp_package.main(
            ["--out", str(out), "--install", "--install-root", str(root)], repo=REPO
        )
        == 0
    )

    target = root / "old-school-programming" / VERSION
    success = json.loads((target / ".success").read_text(encoding="utf-8"))
    assert success["plugin_name"] == "old-school-programming"
    assert success["registry"] == "local"
    assert success["version"] == VERSION
    assert success["name"] == "local:old-school-programming"
    assert isinstance(success["installed_at"], int)
    assert (target / ".trae-plugin" / "plugin.json").is_file()
    assert (target / "skills" / "osp-workflow" / "protocol.md").is_file()


def test_install_prunes_sibling_versions(tmp_path):
    out = tmp_path / "plugin"
    assert build(out) == 0
    root = tmp_path / "local"
    plugin_dir = root / "old-school-programming"
    (plugin_dir / "0.1.2").mkdir(parents=True)
    (plugin_dir / "0.1.2" / "stale.txt").write_text("old\n", encoding="utf-8")
    (plugin_dir / "1.0.0").mkdir()
    (plugin_dir / "1.0.0" / "stale.txt").write_text("older\n", encoding="utf-8")

    target = osp_package.install(out, root, version=VERSION)

    assert target == plugin_dir / VERSION
    assert sorted(path.name for path in plugin_dir.iterdir()) == [VERSION]
