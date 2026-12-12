"""K95: the Super-Agent two-layer role contract.

The router (AM) owns intake, one branch/worktree, the PM handoff, merge, and
close. The worker lead (PM) owns every delivery item: the single client
interface, the requirement artifact, the specialist chain, the review loop, and
the post-review commit batch. The decision lead (architect / algo-designer)
owns a user-initiated architecture/algorithm route end to end.
"""
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return " ".join((REPO / path).read_text(encoding="utf-8").split())


def test_protocol_defines_the_three_lead_roles():
    protocol = read("skills/osp-workflow/protocol.md")
    for token in (
        "## Lead roles",
        "**Router**",
        "**Worker lead**",
        "**Decision lead**",
        "Delivery: feature, bug, refactor, experiment, mvp",
        "Decision: architecture, algorithm",
        "user-initiated",
    ):
        assert token in protocol, token


def test_shared_stage_five_wakes_the_ui_designer():
    protocol = read("skills/osp-workflow/protocol.md")
    rule = (
        "During implementation, wake `ui-designer` when the request touches "
        "user interfaces, 3D modeling, or game assets."
    )
    assert rule in protocol
    assert (REPO / "roles" / "ui-designer" / "SKILL.md").is_file()


def test_am_role_is_the_router_only():
    am = read("roles/am/SKILL.md")
    assert "router" in am
    assert "hand the whole item to the Product Manager" in am
    assert "handoff target is the PM" in am
    assert "no specialist routing" in am.lower()
    assert "architecture and Algorithm" not in am or "not in that path" in am
    assert "route it to the right specialist" not in am


def test_pm_role_is_the_delivery_worker_lead():
    pm = read("roles/pm/SKILL.md")
    for token in (
        "worker lead",
        "single delivery-route client interface",
        "requirement commit",
        "post-review commit batch",
        "at most twice per stage",
        "one convergence pass",
        "done signal",
    ):
        assert token in pm, token


def test_decision_leads_are_user_initiated():
    architect = read("roles/architect/SKILL.md")
    algo = read("roles/algo-designer/SKILL.md")
    for text in (architect, algo):
        assert "decision lead" in text
        assert "client" in text
        assert "Delivery worker" in text
        assert "do not commit" in text or "never commit" in text
    route = read("skills/osp-architecture/routes/architecture-decision.md")
    assert "architect (user-initiated decision lead)" in route
    assert "AM checklist" not in route


def test_workers_do_not_commit_and_write_worklogs():
    engineer = read("roles/engineer/SKILL.md")
    reviewer = read("roles/reviewer/SKILL.md")
    assert "do not commit" in engineer
    assert "Append your worklog" in engineer
    assert "never edit code" in reviewer
    assert "never commit" in reviewer
    assert "uncommitted worktree" in reviewer


def test_delivery_commit_flow_is_requirement_then_post_review_batch():
    protocol = read("skills/osp-workflow/protocol.md")
    for token in (
        "Requirement commit",
        "Post-review batch",
        "architecture documents",
        "implementation documents",
        "code and tests",
        "`.osp/` worklogs, board, and plan",
        "One request per commit",
    ):
        assert token in protocol, token


def test_one_work_item_uses_one_branch_and_one_worktree():
    protocol = read("skills/osp-workflow/protocol.md")
    dispatch = read("skills/osp-triage/references/osp-dispatch.md")
    assert "one delivery work item = one branch = one worktree" in protocol
    assert "per-role session child branches are retired" in protocol
    assert "per-role session branch" in dispatch
    assert "one worktree" in dispatch


def test_direct_handoff_chain_is_router_pm_specialist():
    protocol = read("skills/osp-workflow/protocol.md")
    dispatch = read("skills/osp-triage/references/osp-dispatch.md")
    for text in (protocol, dispatch):
        assert "router -> PM" in text
        assert "PM -> specialist" in text


def test_shared_skills_name_the_route_leads():
    triage = read("skills/osp-triage/references/osp-triage.md")
    attention = read("skills/osp-attention/references/osp-attention.md")
    merge = read("skills/osp-pr/references/osp-merge.md")
    assert "router" in triage and "decision lead" in triage
    assert "PM worker lead is the single presenter" in attention
    assert "direct-mode handoff" in attention or "decision lead" in attention
    assert "router is the only merger" in merge
    assert "worker lead signaled done" in merge.lower()


def test_delivery_routes_have_no_am_checklist():
    routes = [
        "skills/osp-feature/routes/feature-agile.md",
        "skills/osp-feature/routes/feature-architecture.md",
        "skills/osp-bug/routes/bug-agile.md",
        "skills/osp-bug/routes/bug-architecture.md",
        "skills/osp-refactor/routes/refactor-agile.md",
        "skills/osp-refactor/routes/refactor-architecture.md",
        "skills/osp-experiment/routes/experiment-diagnostic.md",
        "skills/osp-experiment/routes/experiment-validation.md",
        "skills/osp-mvp/routes/mvp-greenfield.md",
    ]
    for path in routes:
        text = read(path)
        assert "AM checklist" not in text, path
        assert "Route checklist" in text or "Decision-lead checklist" in text, path
