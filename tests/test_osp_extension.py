"""K98: the declarative OSP extension registry and its validator."""

import json
from pathlib import Path

from scripts import osp_extension

REPO = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return " ".join((REPO / path).read_text(encoding="utf-8").split())


def write_registry(root: Path, data) -> None:
    osp = root / ".osp"
    osp.mkdir(parents=True, exist_ok=True)
    (osp / "extensions.json").write_text(json.dumps(data), encoding="utf-8")


def write_plan(root: Path, enabled: str) -> None:
    osp = root / ".osp"
    osp.mkdir(parents=True, exist_ok=True)
    (osp / "plan.md").write_text(
        "# Session checklist\n\n- Extensions: %s\n" % enabled, encoding="utf-8")


def write_skill(root: Path, rel: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "---\nname: ext-demo\ndescription: 'demo'\n---\n\n# Demo\n",
        encoding="utf-8")


def entry(**overrides):
    data = {
        "id": "demo",
        "title": "Demo discipline",
        "stages": ["specify", "review"],
        "enforcement": "advisory",
    }
    data.update(overrides)
    return data


def registry(*entries):
    return {"schema_version": 1, "extensions": list(entries)}


def test_missing_registry_is_empty(tmp_path, capsys):
    registered, enabled, errors = osp_extension.check(tmp_path)
    assert (registered, enabled, errors) == (0, 0, [])
    assert osp_extension.main(["check", "--root", str(tmp_path)]) == 0
    assert "extensions: OK (0 registered, 0 enabled)" in capsys.readouterr().out


def test_valid_registry_and_enabled_skill(tmp_path, capsys):
    write_registry(tmp_path, registry(entry(skill="skills/ext-demo/SKILL.md")))
    write_skill(tmp_path, "skills/ext-demo/SKILL.md")
    write_plan(tmp_path, "demo")
    registered, enabled, errors = osp_extension.check(tmp_path)
    assert (registered, enabled, errors) == (1, 1, [])
    assert osp_extension.main(["list", "--root", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "- demo [enabled]" in out
    assert "advisory" in out


def test_plan_none_keeps_the_extension_available(tmp_path, capsys):
    write_registry(tmp_path, registry(entry()))
    write_plan(tmp_path, "none")
    registered, enabled, errors = osp_extension.check(tmp_path)
    assert (registered, enabled, errors) == (1, 0, [])
    assert osp_extension.main(["list", "--root", str(tmp_path)]) == 0
    assert "- demo [available]" in capsys.readouterr().out


def test_empty_registry_file_is_schema_one(tmp_path):
    data = json.loads(
        (REPO / ".osp/extensions.json").read_text(encoding="utf-8"))
    assert data == {"schema_version": 1, "extensions": []}
    write_registry(tmp_path, data)
    assert osp_extension.check(tmp_path) == (0, 0, [])


def test_invalid_registry_cases(tmp_path):
    write_skill(tmp_path, "skills/ext-demo/README.md")
    cases = [
        ("unknown stage", registry(entry(stages=["deploy"]))),
        ("bad enforcement", registry(entry(enforcement="mandatory"))),
        ("duplicate id", registry(entry(), entry(title="Again"))),
        ("missing skill", registry(entry(skill="skills/ext-demo/SKILL.md"))),
        ("absolute skill", registry(entry(skill="/tmp/SKILL.md"))),
        ("non-SKILL skill",
         registry(entry(skill="skills/ext-demo/README.md"))),
        ("document section", registry(entry(documents=[
            {"glob": "docs/specs/*.md", "required_sections": ["Analysis"]}]))),
        ("document unknown key", registry(entry(documents=[
            {"glob": "docs/specs/*.md",
             "required_sections": ["## Analysis"], "optional": True}]))),
        ("unknown key", registry(entry(owner="pm"))),
        ("registry unknown key",
         {"schema_version": 1, "extensions": [], "owner": "pm"}),
        ("path escape", registry(entry(skill="../outside/SKILL.md"))),
        ("non-string stage", registry(entry(stages=[{"stage": "specify"}]))),
        ("schema version", {"schema_version": 2, "extensions": []}),
    ]
    for label, data in cases:
        write_registry(tmp_path, data)
        registered, enabled, errors = osp_extension.check(tmp_path)
        assert errors, label
        assert osp_extension.main(
            ["check", "--root", str(tmp_path)]) == 1, label


def test_unknown_enabled_id_fails(tmp_path):
    write_registry(tmp_path, registry(entry()))
    write_plan(tmp_path, "demo, ghost")
    _, _, errors = osp_extension.check(tmp_path)
    assert any("ghost" in error for error in errors)


def test_duplicate_extensions_lines_fail(tmp_path):
    write_registry(tmp_path, registry(entry()))
    osp = tmp_path / ".osp"
    osp.mkdir(exist_ok=True)
    (osp / "plan.md").write_text(
        "# Session checklist\n\n- Extensions: demo\n- Extensions: demo\n",
        encoding="utf-8")
    _, _, errors = osp_extension.check(tmp_path)
    assert any("one '- Extensions:' line" in error for error in errors)


def test_registry_example_template_is_valid(tmp_path):
    example = json.loads(
        (REPO / "templates/extension/registry.example.json").read_text(
            encoding="utf-8"))
    write_registry(tmp_path, example)
    write_plan(tmp_path, "none")
    registered, enabled, errors = osp_extension.check(tmp_path)
    assert (registered, errors) == (1, [])


def test_workflow_protocol_docs_and_templates_carry_the_contract():
    workflow = read("skills/osp-workflow/protocol.md")
    assert "**Extensions**" in workflow
    assert "Attention budget / Extensions" in workflow
    assert "python scripts/osp_extension.py check" in workflow
    assert "BLOCKED: invalid extensions" in workflow

    protocol = read("skills/osp-workflow/protocol.md")
    for token in (
        "## Extension interface",
        ".osp/extensions.json",
        "Stage 0 reads the",
        "framing",
        "required",
        "no eighth work type",
        "never execute code",
        "skills/osp-workflow/osp-extension.md",
    ):
        assert token in protocol, token

    for path in (
        "skills/osp-architecture/routes/architecture-decision.md",
        "skills/osp-algorithm/routes/algorithm-decision.md",
    ):
        route = read(path)
        assert "## Extension checks" in route, path
        assert "osp_extension.py check" in route, path
        assert "BLOCKED: invalid extensions" in route, path

    skill = read("skills/osp-workflow/osp-extension.md")
    for token in (
        "Registry schema",
        "Activation",
        "Stage application",
        "Adding a discipline",
        "No executable hooks",
        "advisory",
    ):
        assert token in skill, token

    for path in (
        "templates/extension/registry.example.json",
        "templates/extension/discipline-skill.md",
        ".osp/extensions.json",
    ):
        assert (REPO / path).is_file(), path

    readme = read("docs/README.md")
    sad5 = read("docs/sad/05_building_block_view.md")
    sad8 = read("docs/sad/08_crosscutting_concepts.md")
    sad9 = read("docs/sad/09_architecture_decisions.md")
    assert "osp-extension" in readme
    assert "extension contract" in sad5.lower()
    assert "Extension interface" in sad8
    assert "2026-12-10-osp-extension-interface.md" in sad9
