from datetime import datetime
from typing import Any

from app.schemas.work_queue import NextBestAction


TERMINAL_LEAD_STATUSES = {"converted", "lost"}
ACTIVE_FOLLOW_UP_STATUSES = {"generated", "approved", "sent"}


def _has_value(value: Any) -> bool:
    return value is not None and str(value).strip() != ""



def build_next_best_action(
    lead,
    latest_follow_up,
    latest_customer_reply,
) -> dict[str, Any]:
    """Return a deterministic, explainable next-best-action decision.

    This is intentionally rule-based in stages 1-4. Stage 5 will replace
    or augment this decision layer with the LangGraph agent workflow.
    """

    status = (lead.status or "new").lower().strip()
    industry = (lead.industry or "real_estate").lower().strip()
    classification = (lead.classification or "low").lower().strip()
    phone_available = _has_value(lead.phone)

    follow_up_status = (
        latest_follow_up.status.lower().strip()
        if latest_follow_up and latest_follow_up.status
        else None
    )

    # Terminal leads should never enter an active work queue.
    if status in TERMINAL_LEAD_STATUSES:
        return {
            "recommended_action": NextBestAction.NO_ACTION,
            "priority": "none",
            "priority_score": 0,
            "reason": f"Lead lifecycle is '{status}'. No sales action is required.",
        }

    # A customer has already replied to the latest follow-up.
    # The reply should be handled before another automated follow-up.
    if follow_up_status == "replied":
        return {
            "recommended_action": NextBestAction.QUALIFY,
            "priority": "high",
            "priority_score": 95,
            "reason": "Customer replied to the latest follow-up; review the reply and continue qualification.",
        }

    # If a follow-up is waiting to be sent, human approval/send is the next action.
    if follow_up_status in {"generated", "approved"}:
        action = (
            NextBestAction.FOLLOW_UP
            if follow_up_status == "generated"
            else NextBestAction.FOLLOW_UP
        )
        reason = (
            "AI follow-up is generated and requires approval before sending."
            if follow_up_status == "generated"
            else "AI follow-up is approved and ready to send."
        )
        return {
            "recommended_action": action,
            "priority": "high" if classification in {"hot", "warm"} else "medium",
            "priority_score": 90 if classification == "hot" else 75,
            "reason": reason,
        }

    # Once a follow-up has been sent, wait for the customer rather than
    # immediately generating another message.
    if follow_up_status == "sent":
        return {
            "recommended_action": NextBestAction.WAIT_FOR_REPLY,
            "priority": "medium",
            "priority_score": 60 if classification == "hot" else 45,
            "reason": "The latest follow-up has been sent; wait for the customer reply before sending another message.",
        }

    # Medical appointment enquiries need an administrative availability check.
    # This does not provide clinical advice or make clinical decisions.
    if industry == "medical":
        qualification_data = lead.qualification_data or {}
        appointment_required = qualification_data.get("appointment_required")
        department = qualification_data.get("department")

        if appointment_required is True and not _has_value(
            qualification_data.get("availability_confirmed")
        ):
            return {
                "recommended_action": NextBestAction.CHECK_AVAILABILITY,
                "priority": "high",
                "priority_score": 98 if classification == "hot" else 85,
                "reason": "Medical appointment is requested but availability is not confirmed.",
            }

        if not department or appointment_required is None:
            return {
                "recommended_action": NextBestAction.QUALIFY,
                "priority": "high" if classification == "hot" else "medium",
                "priority_score": 88 if classification == "hot" else 68,
                "reason": "Medical enquiry is missing key administrative qualification details.",
            }

    # Real-estate/general qualification gaps.
    missing_fields = []
    for field_name, label in (
        ("requirement", "requirement"),
        ("location", "location"),
        ("budget", "budget"),
        ("timeline", "timeline"),
    ):
        if not _has_value(getattr(lead, field_name, None)):
            missing_fields.append(label)

    if missing_fields and classification in {"hot", "warm", "nurture"}:
        return {
            "recommended_action": NextBestAction.QUALIFY,
            "priority": "high" if classification == "hot" else "medium",
            "priority_score": 92 if classification == "hot" else 70,
            "reason": "Qualification is incomplete: " + ", ".join(missing_fields) + ".",
        }

    # High-intent leads with a phone number are suitable for a human call.
    if classification == "hot" and phone_available:
        return {
            "recommended_action": NextBestAction.CALL,
            "priority": "high",
            "priority_score": 82,
            "reason": "Hot lead has a phone number and no active follow-up is pending.",
        }

    if classification in {"hot", "warm"}:
        return {
            "recommended_action": NextBestAction.FOLLOW_UP,
            "priority": "medium",
            "priority_score": 65 if classification == "hot" else 55,
            "reason": "Lead remains active and has no pending follow-up; a new follow-up should be considered.",
        }

    if status == "contacted":
        return {
            "recommended_action": NextBestAction.FOLLOW_UP,
            "priority": "medium",
            "priority_score": 50,
            "reason": "Lead has been contacted but does not currently have an active follow-up.",
        }

    return {
        "recommended_action": NextBestAction.NO_ACTION,
        "priority": "low",
        "priority_score": 20,
        "reason": "No immediate sales action is required based on the current lead data.",
    }
