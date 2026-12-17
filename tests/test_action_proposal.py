"""Action proposal defaults and serialization."""

from github_agent.actions import ActionProposal


def test_proposal_defaults_are_independent():
    first = ActionProposal("one", "update_topics", "low", "Add topics", "Describe the project")
    second = ActionProposal("two", "update_topics", "low", "Add topics", "Describe the project")

    assert first.requires_approval is True
    assert first.reversible is True
    assert first.repository is None
    assert first.payload == {}
    first.payload["proposed"] = ["python"]
    assert second.payload == {}


def test_proposal_to_dict_preserves_overrides_and_copies_nested_payload():
    proposal = ActionProposal(
        id="topics:demo",
        action="update_topics",
        risk="low",
        title="Add topics",
        description="Describe the project",
        repository="demo",
        payload={"proposed": ["python"]},
        reversible=False,
        requires_approval=False,
    )

    data = proposal.to_dict()
    assert data == {
        "id": "topics:demo",
        "action": "update_topics",
        "risk": "low",
        "title": "Add topics",
        "description": "Describe the project",
        "repository": "demo",
        "payload": {"proposed": ["python"]},
        "reversible": False,
        "requires_approval": False,
    }
    data["payload"]["proposed"].append("cli")
    assert proposal.payload == {"proposed": ["python"]}
