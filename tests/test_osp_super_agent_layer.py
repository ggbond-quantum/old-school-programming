"""K95: the Super-Agent two-layer role contract.

The router (AM) owns intake, one branch/worktree, the PM handoff, merge, and
close. The worker lead (PM) owns every delivery item: the single client
interface, the requirement artifact, the specialist chain, the review loop, and
the post-review commit batch. The architect and algo-designer are review roles
and PM-dispatched design specialists.
"""
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return (REPO / path).read_text(encoding="utf-8")


def flat(path: str) -> str:
    return " ".join(read(path).split())


def section(text: str, heading: str) -> str:
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def table_rows(block: str) -> list[list[str]]:
    """The first markdown table in a block, as cell rows (no separator)."""
    rows = []
    for line in block.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            if rows:
                break
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if all(set(c) <= {"-", " ", ":"} for c in cells):
            continue
        rows.append(cells)
    return rows


def stage_tables(text: str) -> list[list[list[str]]]:
    """Every numbered stage table (rows `| <n> | stage | owner | ... |`)."""
    tables = []
    current = []
    for line in text.splitlines():
        line = line.strip()
        if re.match(r"^\| \d+ \|", line):
            current.append([c.strip() for c in line.strip("|").split("|")])
        elif current:
            tables.append(current)
            current = []
    if current:
        tables.append(current)
    return tables


def lead_assignment():
    text = read("skills/osp-workflow/protocol.md")
    rows = table_rows(section(text, "## Lead roles (assignment)"))
    header = rows[0]
    router = next(i for i, c in enumerate(header) if "Router" in c)
    lead = next(i for i, c in enumerate(header) if "Worker lead" in c)
    return rows[1:], router, lead


def test_protocol_defines_the_two_lead_roles():
    body, router, lead = lead_assignment()
    assert body
    for row in body:
        assert "`am`" in row[router], row
        assert "`pm`" in row[lead], row


def test_delivery_commit_flow_is_requirement_then_post_review_batch():
    git = flat("skills/osp-workflow/delivery-git.md")
    for token in (
        "Requirement commit",
        "Post-review batch",
        "architecture documents",
        "implementation documents",
        "code and tests",
    ):
        assert token in git, token


def test_one_work_item_uses_the_item_branch_pattern():
    protocol = flat("skills/osp-workflow/protocol.md")
    assert "feat/K<n>-<slug>" in protocol


def test_direct_handoff_chain_is_router_pm_specialist():
    # The assignment table hands the item from the router column to the
    # worker-lead column; the worker-order chain runs PM -> specialists -> PM.
    body, router, lead = lead_assignment()
    assert router < lead
    for row in body:
        assert "`am`" in row[router] and "`pm`" in row[lead], row
    text = read("skills/osp-workflow/protocol.md")
    order = section(text, "## Worker order")
    chain = re.search(r"```text\s*(.*?)```", order, re.S).group(1)
    roles = [token.strip().lower() for token in chain.split("->")]
    assert roles[0] == "pm" and roles[-1] == "pm", roles
    assert "engineer" in roles and "reviewer" in roles, roles
    engineer = roles.index("engineer")
    assert any("designer" in r for r in roles[1:engineer]), roles
    assert engineer < roles.index("reviewer"), roles


def test_delivery_routes_follow_the_worker_order():
    routes = [
        "skills/osp-feature/routes/feature-agile.md",
        "skills/osp-feature/routes/feature-refactor.md",
        "skills/osp-bug/routes/bug-agile.md",
        "skills/osp-bug/routes/bug-refactor.md",
        "skills/osp-experiment/routes/experiment-diagnostic.md",
        "skills/osp-experiment/routes/experiment-validation.md",
        "skills/osp-mvp/routes/mvp-greenfield.md",
    ]
    lane = read("skills/osp-refactor/references/tlarge-lane.md")
    for path in routes:
        text = read(path)
        if "refactor" in path:
            text = text + "\n" + lane
        tables = stage_tables(text)
        assert tables, path
        for table in tables:
            owners = [row[2].lower() for row in table]
            assert "router" in owners[0], (path, owners)
            pm = next(i for i, o in enumerate(owners) if "pm" in o or "worker lead" in o)
            review = next(i for i, o in enumerate(owners) if "reviewer" in o)
            assert pm < review, (path, owners)
        assert "engineer" in text, path
        assert "reviewer" in text, path
        assert "decision lead" not in text, path

    diagnostic = read("skills/osp-experiment/routes/experiment-diagnostic.md")
    framing = next(
        row
        for table in stage_tables(diagnostic)
        for row in table
        if "framing" in row[1].lower()
    )
    assert "pm" in framing[2].lower()
    validation = read("skills/osp-experiment/routes/experiment-validation.md")
    review = next(
        row
        for table in stage_tables(validation)
        for row in table
        if row[1].lower() == "review"
    )
    assert "reviewer" in review[2].lower()
    for path in (
        "skills/osp-feature/routes/feature-agile.md",
        "skills/osp-feature/routes/feature-refactor.md",
        "skills/osp-bug/routes/bug-agile.md",
        "skills/osp-bug/routes/bug-refactor.md",
        "skills/osp-experiment/routes/experiment-validation.md",
        "skills/osp-mvp/routes/mvp-greenfield.md",
    ):
        text = read(path)
        if "refactor" in path:
            text = text + "\n" + lane
        owners = [row[2].lower() for table in stage_tables(text) for row in table]
        assert any("client" in o for o in owners), path

    for path in routes:
        text = read(path)
        assert "algo-designer" in text or "waiver" in text, path
