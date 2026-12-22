from types import SimpleNamespace

from app.agentic.lead_workflow import (
    LeadAgentWorkflow,
    _route_after_action,
    merge_qualification_into_lead,
)
from app.schemas.qualification import LeadQualification
from app.schemas.work_queue import NextBestAction
from app.services.qualification_service import apply_scoring_result


def test_qualification_merge_preserves_existing_values_when_ai_returns_null():
    lead = SimpleNamespace(
        budget="₹80 lakh",
        location="Lucknow",
        requirement="3 BHK apartment",
        timeline="within 3 months",
        intent="purchase",
        qualification_data={"bhk": "3", "facing": "east"},
        qualification_confidence=0.72,
    )
    qualification = LeadQualification(
        industry="real_estate",
        budget=None,
        location="",
        requirement=None,
        timeline="within 30 days",
        intent=None,
        qualification_data={"bhk": None, "parking": True},
        confidence=0.91,
    )

    merge_qualification_into_lead(lead, qualification)

    assert lead.budget == "₹80 lakh"
    assert lead.location == "Lucknow"
    assert lead.requirement == "3 BHK apartment"
    assert lead.timeline == "within 30 days"
    assert lead.intent == "purchase"
    assert lead.qualification_data == {
        "bhk": "3",
        "facing": "east",
        "parking": True,
    }
    assert lead.qualification_confidence == 0.91


def test_conditional_router_covers_all_supported_actions():
    expected = {
        NextBestAction.QUALIFY: "route_qualify",
        NextBestAction.FOLLOW_UP: "generate_follow_up",
        NextBestAction.CALL: "route_call",
        NextBestAction.CHECK_AVAILABILITY: "route_check_availability",
        NextBestAction.WAIT_FOR_REPLY: "route_wait_for_reply",
        NextBestAction.MARK_LOST: "route_mark_lost",
        NextBestAction.NO_ACTION: "route_no_action",
    }

    for action, node_name in expected.items():
        state = {"next_best_action": {"recommended_action": action}}
        assert _route_after_action(state) == node_name


def test_workflow_graph_compiles():
    # Graph construction should not connect to the database or call an AI provider.
    workflow = LeadAgentWorkflow(db=object())
    assert workflow.graph is not None


def test_scoring_does_not_overwrite_lead_lifecycle_status():
    lead = SimpleNamespace(
        status="new",
        score=0,
        classification="low",
        score_reasons=None,
    )

    apply_scoring_result(
        lead,
        {"score": 87, "classification": "HOT", "reasons": ["Strong intent"]},
    )

    assert lead.status == "new"
    assert lead.classification == "hot"
    assert lead.score == 87
    assert lead.score_reasons == "Strong intent"
