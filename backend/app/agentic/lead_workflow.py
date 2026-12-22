from __future__ import annotations

from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph
from sqlalchemy.orm import Session

from app.agents.follow_up_agent import FollowUpAgent
from app.agents.lead_qualification_agent import LeadQualificationAgent
from app.models.conversation import Conversation
from app.models.follow_up_message import FollowUpMessage as FollowUpMessageModel
from app.models.lead import Lead
from app.models.message import Message
from app.schemas.qualification import LeadQualification
from app.services.next_best_action_service import build_next_best_action
from app.services.scoring_service import score_lead


class LeadAgentState(TypedDict, total=False):
    lead_id: int
    lead: Lead
    conversation: Conversation | None
    conversation_context: str
    qualification: LeadQualification | None
    score: int
    classification: str
    next_best_action: dict[str, Any]
    action_status: str
    follow_up: dict[str, Any] | None
    errors: list[str]


def _append_error(state: LeadAgentState, message: str) -> list[str]:
    return [*state.get("errors", []), message]


def _has_extracted_value(value: Any) -> bool:
    """Return False for null/blank extraction values so existing data survives."""
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return True


def merge_qualification_into_lead(
    lead: Lead,
    qualification: LeadQualification,
) -> None:
    """Apply non-empty extracted values without erasing known lead data."""
    for field_name in (
        "budget",
        "location",
        "requirement",
        "timeline",
        "intent",
    ):
        value = getattr(qualification, field_name, None)
        if _has_extracted_value(value):
            setattr(lead, field_name, value.strip() if isinstance(value, str) else value)

    existing_data = dict(lead.qualification_data or {})
    extracted_data = qualification.qualification_data or {}
    for key, value in extracted_data.items():
        if _has_extracted_value(value):
            existing_data[key] = value
    lead.qualification_data = existing_data

    # Confidence describes the latest extraction attempt; it is not a customer fact.
    lead.qualification_confidence = qualification.confidence


def _build_conversation_context(db: Session, conversation: Conversation) -> str:
    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conversation.id)
        .order_by(Message.created_at.asc(), Message.id.asc())
        .all()
    )

    lines: list[str] = []
    for message in messages:
        direction = (message.direction or "").lower()
        speaker = "Customer" if direction in {"inbound", "customer"} else "Business"
        if message.content and message.content.strip():
            lines.append(f"{speaker}: {message.content.strip()}")
    return "\n".join(lines)


def load_lead(state: LeadAgentState, db: Session) -> LeadAgentState:
    lead = db.query(Lead).filter(Lead.id == state["lead_id"]).first()
    if not lead:
        return {"errors": _append_error(state, "Lead not found.")}
    return {"lead": lead}


def load_conversation(state: LeadAgentState, db: Session) -> LeadAgentState:
    lead = state.get("lead")
    if not lead:
        return {"conversation": None, "conversation_context": ""}

    conversation = (
        db.query(Conversation)
        .filter(Conversation.lead_id == lead.id)
        .order_by(Conversation.created_at.desc(), Conversation.id.desc())
        .first()
    )
    if not conversation:
        return {"conversation": None, "conversation_context": ""}

    return {
        "conversation": conversation,
        "conversation_context": _build_conversation_context(db, conversation),
    }


def qualify_lead(state: LeadAgentState, db: Session) -> LeadAgentState:
    lead = state.get("lead")
    context = state.get("conversation_context", "")
    if not lead or not context.strip():
        return {"qualification": None}

    try:
        qualification = LeadQualificationAgent().qualify(
            message=context,
            industry=lead.industry,
        )
    except Exception as exc:
        return {
            "qualification": None,
            "errors": _append_error(state, f"Qualification failed: {exc}"),
        }

    merge_qualification_into_lead(lead, qualification)
    # Keep database errors visible to the workflow/API; do not disguise them
    # as an AI-provider failure or continue with a broken transaction.
    db.flush()
    return {"qualification": qualification}


def score_lead_node(state: LeadAgentState, db: Session) -> LeadAgentState:
    lead = state.get("lead")
    if not lead:
        return {}

    try:
        result = score_lead(lead)
    except Exception as exc:
        return {"errors": _append_error(state, f"Scoring failed: {exc}")}

    lead.score = result["score"]
    lead.classification = result["classification"].lower()
    lead.score_reasons = " | ".join(result["reasons"])
    db.flush()
    return {"score": lead.score, "classification": lead.classification}


def determine_next_action(state: LeadAgentState, db: Session) -> LeadAgentState:
    lead = state.get("lead")
    if not lead:
        return {"next_best_action": {"recommended_action": "no_action", "priority": "none", "priority_score": 0, "reason": "Lead could not be loaded."}}

    latest_follow_up = (
        db.query(FollowUpMessageModel)
        .filter(FollowUpMessageModel.lead_id == lead.id)
        .order_by(FollowUpMessageModel.created_at.desc(), FollowUpMessageModel.id.desc())
        .first()
    )

    latest_customer_reply = None
    conversation = state.get("conversation")
    if conversation:
        latest_customer_reply = (
            db.query(Message)
            .filter(
                Message.conversation_id == conversation.id,
                Message.direction.in_(["inbound", "customer"]),
            )
            .order_by(Message.created_at.desc(), Message.id.desc())
            .first()
        )

    return {
        "next_best_action": build_next_best_action(
            lead=lead,
            latest_follow_up=latest_follow_up,
            latest_customer_reply=latest_customer_reply,
        )
    }


def generate_follow_up(state: LeadAgentState, db: Session) -> LeadAgentState:
    lead = state.get("lead")
    conversation = state.get("conversation")
    decision = state.get("next_best_action", {})
    action = decision.get("recommended_action")
    action_value = getattr(action, "value", action)

    if not lead or action_value != "follow_up":
        return {"follow_up": None, "action_status": "not_applicable"}
    if lead.status in {"converted", "lost"}:
        return {"follow_up": None, "action_status": "blocked_terminal_lead"}

    latest_follow_up = (
        db.query(FollowUpMessageModel)
        .filter(FollowUpMessageModel.lead_id == lead.id)
        .order_by(FollowUpMessageModel.created_at.desc(), FollowUpMessageModel.id.desc())
        .first()
    )
    if latest_follow_up and latest_follow_up.status in {"generated", "approved", "sent"}:
        return {
            "follow_up": {
                "id": latest_follow_up.id,
                "status": latest_follow_up.status,
                "message": latest_follow_up.message,
                "channel": latest_follow_up.channel,
                "created_at": latest_follow_up.created_at,
            },
            "action_status": "existing_follow_up_reused",
        }

    try:
        result = FollowUpAgent().generate(
            lead=lead,
            conversation_context=state.get("conversation_context", ""),
        )
    except Exception as exc:
        return {
            "follow_up": None,
            "action_status": "follow_up_generation_failed",
            "errors": _append_error(state, f"Follow-up generation failed: {exc}"),
        }

    follow_up = FollowUpMessageModel(
        lead_id=lead.id,
        conversation_id=conversation.id if conversation else None,
        message=result.message,
        channel=result.channel,
        tone=result.tone,
        call_to_action=result.call_to_action,
        reason=result.reason,
        confidence=result.confidence,
        status="generated",
    )
    db.add(follow_up)
    db.flush()
    return {
        "follow_up": {
            "id": follow_up.id,
            "status": follow_up.status,
            "message": follow_up.message,
            "channel": follow_up.channel,
            "created_at": follow_up.created_at,
        },
        "action_status": "generated_pending_approval",
    }


def _action_result(status: str) -> LeadAgentState:
    return {"action_status": status, "follow_up": None}


def route_qualify(state: LeadAgentState) -> LeadAgentState:
    qualification = state.get("qualification")
    return _action_result("qualification_completed" if qualification else "qualification_review_required")


def route_call(state: LeadAgentState) -> LeadAgentState:
    return _action_result("human_call_required")


def route_check_availability(state: LeadAgentState) -> LeadAgentState:
    return _action_result("availability_check_required")


def route_wait_for_reply(state: LeadAgentState) -> LeadAgentState:
    return _action_result("waiting_for_customer_reply")


def route_mark_lost(state: LeadAgentState) -> LeadAgentState:
    # A recommendation must never silently mutate the lead lifecycle.
    return _action_result("human_review_required_before_marking_lost")


def route_no_action(state: LeadAgentState) -> LeadAgentState:
    return _action_result("no_action_required")


def _route_after_action(state: LeadAgentState) -> str:
    decision = state.get("next_best_action", {})
    action = decision.get("recommended_action")
    value = getattr(action, "value", action)
    routes = {
        "qualify": "route_qualify",
        "follow_up": "generate_follow_up",
        "call": "route_call",
        "check_availability": "route_check_availability",
        "wait_for_reply": "route_wait_for_reply",
        "mark_lost": "route_mark_lost",
        "no_action": "route_no_action",
    }
    return routes.get(str(value), "route_no_action")


def finalize(state: LeadAgentState, db: Session) -> LeadAgentState:
    lead = state.get("lead")
    if not lead:
        db.rollback()
        return {"action_status": state.get("action_status", "lead_not_found")}

    try:
        # Non-fatal AI errors are returned to the caller, but valid scoring or
        # qualification updates are still committed. A failed commit is rolled back.
        db.commit()
        db.refresh(lead)
        return {}
    except Exception as exc:
        db.rollback()
        return {
            "errors": _append_error(state, f"Database finalization failed: {exc}"),
            "action_status": "database_error",
        }


class LeadAgentWorkflow:
    """LangGraph orchestration with explicit, non-destructive action routing."""

    def __init__(self, db: Session):
        self.db = db
        self.graph = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(LeadAgentState)
        workflow.add_node("load_lead", lambda state: load_lead(state, self.db))
        workflow.add_node("load_conversation", lambda state: load_conversation(state, self.db))
        workflow.add_node("qualify_lead", lambda state: qualify_lead(state, self.db))
        workflow.add_node("score_lead", lambda state: score_lead_node(state, self.db))
        workflow.add_node("determine_next_action", lambda state: determine_next_action(state, self.db))
        workflow.add_node("generate_follow_up", lambda state: generate_follow_up(state, self.db))
        workflow.add_node("route_qualify", route_qualify)
        workflow.add_node("route_call", route_call)
        workflow.add_node("route_check_availability", route_check_availability)
        workflow.add_node("route_wait_for_reply", route_wait_for_reply)
        workflow.add_node("route_mark_lost", route_mark_lost)
        workflow.add_node("route_no_action", route_no_action)
        workflow.add_node("finalize", lambda state: finalize(state, self.db))

        workflow.add_edge(START, "load_lead")
        workflow.add_edge("load_lead", "load_conversation")
        workflow.add_edge("load_conversation", "qualify_lead")
        workflow.add_edge("qualify_lead", "score_lead")
        workflow.add_edge("score_lead", "determine_next_action")
        workflow.add_conditional_edges(
            "determine_next_action",
            _route_after_action,
            {
                "generate_follow_up": "generate_follow_up",
                "route_qualify": "route_qualify",
                "route_call": "route_call",
                "route_check_availability": "route_check_availability",
                "route_wait_for_reply": "route_wait_for_reply",
                "route_mark_lost": "route_mark_lost",
                "route_no_action": "route_no_action",
            },
        )

        for node_name in (
            "generate_follow_up",
            "route_qualify",
            "route_call",
            "route_check_availability",
            "route_wait_for_reply",
            "route_mark_lost",
            "route_no_action",
        ):
            workflow.add_edge(node_name, "finalize")
        workflow.add_edge("finalize", END)
        return workflow.compile()

    def run(self, lead_id: int) -> LeadAgentState:
        initial_state: LeadAgentState = {
            "lead_id": lead_id,
            "errors": [],
            "follow_up": None,
        }
        return self.graph.invoke(initial_state)
