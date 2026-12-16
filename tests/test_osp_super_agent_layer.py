"""K95: the Super-Agent two-layer role contract.

The router (AM) owns intake, one branch/worktree, the PM handoff, merge, and
close. The worker lead (PM) owns every delivery item: the single client
interface, the requirement artifact, the specialist chain, the review loop, and
the post-review commit batch. The architect and algo-designer are review roles
and PM-dispatched design specialists.
"""
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return " ".join((REPO / path).read_text(encoding="utf-8").split())


def test_protocol_defines_the_two_lead_roles():
    dispatch = read("skills/osp-workflow/dispatch.md")
    for token in (
        "## Lead roles",
        "**Router**",
        "**Worker lead**",
        "Delivery: feature, bug, experiment, mvp",
        "**Architecture and Algorithm**",
        "teaching-review skills, not routes",
    ):
        assert token in dispatch, token


def test_shared_stage_five_wakes_the_ui_designer():
    protocol = read("skills/osp-workflow/protocol.md")
    rule = (
        "During implementation, wake `ui-designer` when the request touches "
        "user interfaces, 3D modeling, or game assets."
    )
    assert rule in protocol
    assert (REPO / "roles" / "ui-designer" / "SOUL.md").is_file()


def test_am_role_is_the_router_only():
    am = read("skills/osp-workflow/dispatch.md")
    assert "router" in am
    assert "hand the whole item to the Product Manager" in am
    assert "handoff target is the PM" in am
    assert "no specialist routing" in am.lower()
    assert "architecture and Algorithm" not in am or "not in that path" in am
    assert "route it to the right specialist" not in am


def test_pm_role_is_the_delivery_worker_lead():
    pm = read("skills/osp-workflow/dispatch.md")
    for token in (
        "worker lead",
        "single delivery-route client interface",
        "requirement commit",
        "post-review commit batch",
        "Stage convergence and handoff budget",
        "done signal",
    ):
        assert token in pm, token


def test_review_roles_are_user_invoked():
    architect = read("skills/osp-architecture/SKILL.md")
    algo = read("skills/osp-algorithm/SKILL.md")
    for text, skill in ((architect, "osp-architecture"), (algo, "osp-algorithm")):
        assert "review" in text.lower()
        assert skill in text
        assert "client" in text
        assert "Teaching review only" in text
    assert "architecture diagrams" in architect
    assert "pseudocode" in algo
    dispatch = read("skills/osp-workflow/dispatch.md")
    assert "do not commit" in dispatch


def test_workers_do_not_commit_and_write_worklogs():
    dispatch = read("skills/osp-workflow/dispatch.md")
    assert "do not commit" in dispatch
    assert "Record your worklog" in dispatch
    assert "osp_events.py" in dispatch
    assert "never edits code" in dispatch
    assert "never commits" in dispatch
    assert "uncommitted worktree" in dispatch


def test_delivery_commit_flow_is_requirement_then_post_review_batch():
    git = read("skills/osp-workflow/delivery-git.md")
    for token in (
        "Requirement commit",
        "Post-review batch",
        "architecture documents",
        "implementation documents",
        "code and tests",
        "`.osp/` worklogs, board, and plan",
        "One request per commit",
    ):
        assert token in git, token


def test_one_work_item_uses_one_branch_and_one_worktree():
    protocol = read("skills/osp-workflow/protocol.md")
    dispatch = read("skills/osp-workflow/dispatch.md")
    git = read("skills/osp-workflow/delivery-git.md")
    assert "one delivery work item = one branch = one worktree" in protocol
    assert "per-role session child branches are retired" in git
    assert "per-role session branch" in dispatch
    assert "one worktree" in dispatch


def test_direct_handoff_chain_is_router_pm_specialist():
    protocol = read("skills/osp-workflow/protocol.md")
    dispatch = read("skills/osp-workflow/dispatch.md")
    for text in (protocol, dispatch):
        assert "router -> PM" in text
        assert "PM -> specialist" in text


def test_shared_skills_name_the_route_leads():
    triage = read("skills/osp-triage/SKILL.md")
    attention = read("skills/osp-attention/SKILL.md")
    merge = read("skills/osp-pr/references/merge.md")
    assert "router" in triage
    assert "decision lead" not in triage
    assert "PM worker lead is the single presenter" in attention
    assert "decision lead" not in attention
    assert "router is the only merger" in merge
    assert "worker lead signaled done" in merge.lower()


def test_delivery_routes_have_no_am_checklist():
    routes = [
        "skills/osp-feature/routes/feature-agile.md",
        "skills/osp-feature/routes/feature-refactor.md",
        "skills/osp-bug/routes/bug-agile.md",
        "skills/osp-bug/routes/bug-refactor.md",
        "skills/osp-experiment/routes/experiment-diagnostic.md",
        "skills/osp-experiment/routes/experiment-validation.md",
        "skills/osp-mvp/routes/mvp-greenfield.md",
    ]
    for path in routes:
        text = read(path)
        assert "AM checklist" not in text, path
        assert "Route checklist" in text or "Decision-lead checklist" in text, path


def test_delivery_routes_follow_the_worker_order():
    dispatch_contract = read("skills/osp-workflow/dispatch.md")
    assert "## Worker order" in dispatch_contract
    assert "PM -> Architecture/Algorithm Designer -> Engineer -> Reviewer -> PM" in dispatch_contract

    routes = [
        "skills/osp-feature/routes/feature-agile.md",
        "skills/osp-feature/routes/feature-refactor.md",
        "skills/osp-bug/routes/bug-agile.md",
        "skills/osp-bug/routes/bug-refactor.md",
        "skills/osp-experiment/routes/experiment-diagnostic.md",
        "skills/osp-experiment/routes/experiment-validation.md",
        "skills/osp-mvp/routes/mvp-greenfield.md",
    ]
    lane = "skills/osp-refactor/references/tlarge-lane.md"
    for path in routes:
        text = read(path)
        if "refactor" in path:
            text = text + read(lane)
        assert "| 1 | intake | router |" in text, path
        assert "engineer" in text, path
        assert "reviewer" in text, path
        assert "decision lead" not in text, path

    diagnostic = read("skills/osp-experiment/routes/experiment-diagnostic.md")
    assert "| 2 | framing | pm (worker lead) |" in diagnostic
    validation = read("skills/osp-experiment/routes/experiment-validation.md")
    assert "| 8 | review | reviewer |" in validation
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
            text = text + read(lane)
        assert "client (PM presents)" in text, path

    for path in routes:
        text = read(path)
        assert "algo-designer" in text or "waiver" in text, path
