from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.campaign import Campaign
from app.models.lead import Lead
from app.schemas.lead import (
    LeadClassification,
    LeadCreate,
    LeadDashboardSummary,
    LeadResponse,
    LeadStatus,
    LeadStatusUpdate,
    FollowUpMessage,
    FollowUpMessageHistory,
    FollowUpStatus,
    FollowUpStatusUpdate,
    FollowUpReplyRequest,
    FollowUpReplyResponse,
)
from app.services.scoring_service import score_lead
from app.agents.follow_up_agent import FollowUpAgent
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.follow_up_message import FollowUpMessage as FollowUpMessageModel
from app.schemas.work_queue import (
    NextBestActionResponse,
    WorkQueueItem,
    WorkQueueResponse,
)
from app.services.work_queue_service import build_work_queue_item

ALLOWED_STATUS_TRANSITIONS = {
    LeadStatus.NEW: {
        LeadStatus.CONTACTED,
        LeadStatus.LOST,
    },
    LeadStatus.CONTACTED: {
        LeadStatus.FOLLOW_UP,
        LeadStatus.CONVERTED,
        LeadStatus.LOST,
    },
    LeadStatus.FOLLOW_UP: {
        LeadStatus.CONTACTED,
        LeadStatus.CONVERTED,
        LeadStatus.LOST,
    },
    LeadStatus.LOST: {
        LeadStatus.NEW,
    },
    LeadStatus.CONVERTED: set(),
}


router = APIRouter(
    prefix="/api/leads",
    tags=["Leads"],
)


@router.post(
    "/",
    response_model=LeadResponse,
)
def create_lead(
    lead_data: LeadCreate,
    db: Session = Depends(get_db),
):
    lead_data_dict = lead_data.model_dump()

    lead_data_dict["industry"] = lead_data.industry.value

    campaign_id = lead_data_dict.get("campaign_id")

    if campaign_id is not None:
        campaign = (
            db.query(Campaign)
            .filter(Campaign.id == campaign_id)
            .first()
        )

        if not campaign:
            raise HTTPException(
                status_code=404,
                detail="Campaign not found.",
            )

        # Keep campaign name available for
        # backward compatibility and reporting.
        lead_data_dict["campaign"] = campaign.name

    lead = Lead(**lead_data_dict)

    # AI qualification/scoring
    scoring_result = score_lead(lead)

    lead.score = scoring_result["score"]

    lead.classification = (
        scoring_result["classification"].lower()
    )

    lead.score_reasons = " | ".join(
        scoring_result["reasons"]
    )

    # Sales lifecycle must always start as NEW.
    lead.status = LeadStatus.NEW.value

    db.add(lead)
    db.commit()
    db.refresh(lead)

    return lead


@router.get(
    "/",
    response_model=list[LeadResponse],
)
def get_leads(
    industry: str | None = Query(
        default=None,
        description="Filter by industry, e.g. real_estate or medical.",
    ),
    classification: LeadClassification | None = Query(
        default=None,
        description="Filter by AI classification: hot, warm, nurture, low.",
    ),
    status: LeadStatus | None = Query(
        default=None,
        description="Filter by sales lifecycle status.",
    ),
    source: str | None = Query(
        default=None,
        description="Filter by lead source, e.g. facebook.",
    ),
    page: int = Query(
        default=1,
        ge=1,
        description="Page number.",
    ),
    page_size: int = Query(
        default=20,
        ge=1,
        le=100,
        description="Number of leads per page.",
    ),
    db: Session = Depends(get_db),
):
    query = db.query(Lead)

    if industry:
        query = query.filter(
            Lead.industry == industry
        )

    if classification:
        query = query.filter(
            Lead.classification == classification.value
        )

    if status:
        query = query.filter(
            Lead.status == status.value
        )

    if source:
        query = query.filter(
            Lead.source == source
        )

    offset = (page - 1) * page_size

    return (
        query
        .order_by(Lead.created_at.desc())
        .offset(offset)
        .limit(page_size)
        .all()
    )

@router.get(
    "/dashboard/summary",
    response_model=LeadDashboardSummary,
)
def get_dashboard_summary(
    industry: str | None = Query(
        default=None,
        description="Optional industry filter.",
    ),
    source: str | None = Query(
        default=None,
        description="Optional lead source filter.",
    ),
    db: Session = Depends(get_db),
):
    query = db.query(Lead)

    if industry:
        query = query.filter(
            Lead.industry == industry
        )

    if source:
        query = query.filter(
            Lead.source == source
        )

    leads = query.all()

    total_leads = len(leads)

    classification_counts = {
        "hot": 0,
        "warm": 0,
        "nurture": 0,
        "low": 0,
    }

    status_counts = {
        "new": 0,
        "contacted": 0,
        "follow_up": 0,
        "converted": 0,
        "lost": 0,
    }

    industry_counts: dict[str, int] = {}
    source_counts: dict[str, int] = {}

    for lead in leads:

        # AI classification
        if lead.classification in classification_counts:
            classification_counts[
                lead.classification
            ] += 1

        # Sales lifecycle
        if lead.status in status_counts:
            status_counts[
                lead.status
            ] += 1

        # Industry
        if lead.industry:
            industry_counts[lead.industry] = (
                industry_counts.get(
                    lead.industry,
                    0,
                )
                + 1
            )

        # Source
        if lead.source:
            source_counts[lead.source] = (
                source_counts.get(
                    lead.source,
                    0,
                )
                + 1
            )

    converted_count = status_counts["converted"]

    conversion_rate = (
        round(
            (converted_count / total_leads) * 100,
            2,
        )
        if total_leads > 0
        else 0.0
    )

    return {
        "total_leads": total_leads,
        "classifications": classification_counts,
        "statuses": status_counts,
        "industries": industry_counts,
        "sources": source_counts,
        "conversion_rate": conversion_rate,
    }

@router.get(
    "/work-queue",
    response_model=WorkQueueResponse,
)
def get_work_queue(
    industry: str | None = Query(
        default=None,
        description="Optional industry filter, e.g. real_estate or medical.",
    ),
    classification: LeadClassification | None = Query(
        default=None,
        description="Optional AI classification filter.",
    ),
    limit: int = Query(
        default=20,
        ge=1,
        le=100,
        description="Maximum number of actionable leads to return.",
    ),
    db: Session = Depends(get_db),
):
    """Return the prioritized sales work queue.

    The queue is deterministic and explainable in stages 1-4. It does not
    send messages or perform external actions automatically.
    """
    query = db.query(Lead).filter(
        Lead.status.notin_([LeadStatus.CONVERTED.value, LeadStatus.LOST.value])
    )

    if industry:
        query = query.filter(Lead.industry == industry)

    if classification:
        query = query.filter(
            Lead.classification == classification.value
        )

    leads = query.all()
    items = [build_work_queue_item(db, lead) for lead in leads]
    total = len(items)

    # Highest business priority first, then AI score, then most recently updated.
    items.sort(
        key=lambda item: (
            item["priority_score"],
            item["score"],
            item["updated_at"],
        ),
        reverse=True,
    )

    items = items[:limit]

    return WorkQueueResponse(
        total=total,
        high_priority=sum(
            1 for item in items if item["priority"] == "high"
        ),
        items=[WorkQueueItem(**item) for item in items],
    )


@router.get(
    "/{lead_id}/next-best-action",
    response_model=NextBestActionResponse,
)
def get_next_best_action(
    lead_id: int,
    db: Session = Depends(get_db),
):
    """Return the current explainable next-best-action recommendation."""
    lead = (
        db.query(Lead)
        .filter(Lead.id == lead_id)
        .first()
    )

    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found.",
        )

    item = build_work_queue_item(db, lead)

    return NextBestActionResponse(
        lead_id=lead.id,
        recommended_action=item["recommended_action"],
        priority=item["priority"],
        priority_score=item["priority_score"],
        reason=item["reason"],
        phone_available=item["phone_available"],
        latest_follow_up_status=item["latest_follow_up_status"],
        latest_customer_reply_at=item["latest_customer_reply_at"],
    )

@router.post(
    "/{lead_id}/generate-follow-up",
    response_model=FollowUpMessage,
)

def generate_follow_up(
    lead_id: int,
    db: Session = Depends(get_db),
):
    """
    Generate and persist an AI follow-up message for a lead.

    The generated message is stored with status='generated'.
    It is not sent to the customer automatically.
    """

    lead = (
        db.query(Lead)
        .filter(Lead.id == lead_id)
        .first()
    )

    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found.",
        )

    # Do not generate follow-ups for completed leads.
    if lead.status in {
        LeadStatus.CONVERTED.value,
        LeadStatus.LOST.value,
    }:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Follow-up generation is not allowed "
                f"for a lead with status '{lead.status}'."
            ),
        )

    # Find the latest conversation for this lead.
    conversation = (
        db.query(Conversation)
        .filter(Conversation.lead_id == lead.id)
        .order_by(
            Conversation.created_at.desc()
        )
        .first()
    )

    conversation_context = ""
    conversation_id = None

    if conversation:
        conversation_id = conversation.id

        # Load conversation messages in chronological order.
        messages = (
            db.query(Message)
            .filter(
                Message.conversation_id == conversation.id
            )
            .order_by(
                Message.created_at.asc(),
                Message.id.asc(),
            )
            .all()
        )

        conversation_lines = []

        for message in messages:
            direction = (
                (message.direction or "").lower()
            )

            speaker = (
                "Customer"
                if direction in (
                    "inbound",
                    "customer",
                )
                else "Business"
            )

            if message.content and message.content.strip():
                conversation_lines.append(
                    f"{speaker}: "
                    f"{message.content.strip()}"
                )

        conversation_context = "\n".join(
            conversation_lines
        )

    # Generate the follow-up using the AI agent.
    agent = FollowUpAgent()

    result = agent.generate(
        lead=lead,
        conversation_context=conversation_context,
    )

    # Persist the generated follow-up.
    follow_up = FollowUpMessageModel(
        lead_id=lead.id,
        conversation_id=conversation_id,
        message=result.message,
        channel=result.channel,
        tone=result.tone,
        call_to_action=result.call_to_action,
        reason=result.reason,
        confidence=result.confidence,
        status="generated",
    )

    db.add(follow_up)
    db.commit()
    db.refresh(follow_up)

    # Return the same response schema as before.
    return result

@router.patch(
    "/{lead_id}/follow-ups/{follow_up_id}/status",
    response_model=FollowUpMessageHistory,
)
def update_follow_up_status(
    lead_id: int,
    follow_up_id: int,
    payload: FollowUpStatusUpdate,
    db: Session = Depends(get_db),
):
    """Update the lifecycle status of a persisted follow-up."""

    follow_up = (
        db.query(FollowUpMessageModel)
        .filter(
            FollowUpMessageModel.id == follow_up_id,
            FollowUpMessageModel.lead_id == lead_id,
        )
        .first()
    )

    if not follow_up:
        raise HTTPException(status_code=404, detail="Follow-up message not found.")

    current_status = (follow_up.status or FollowUpStatus.GENERATED.value).lower().strip()
    new_status = payload.status.value

    allowed_transitions = {
        FollowUpStatus.GENERATED.value: {FollowUpStatus.APPROVED.value, FollowUpStatus.CANCELLED.value},
        FollowUpStatus.APPROVED.value: {FollowUpStatus.SENT.value, FollowUpStatus.CANCELLED.value},
        FollowUpStatus.SENT.value: {FollowUpStatus.REPLIED.value},
        FollowUpStatus.REPLIED.value: {FollowUpStatus.CONVERTED.value},
        FollowUpStatus.CONVERTED.value: set(),
        FollowUpStatus.CANCELLED.value: set(),
    }

    if new_status == current_status:
        return follow_up

    if new_status not in allowed_transitions.get(current_status, set()):
        raise HTTPException(
            status_code=400,
            detail=(
                f"Invalid follow-up status transition: "
                f"'{current_status}' -> '{new_status}'."
            ),
        )

    follow_up.status = new_status

    try:
        db.commit()
        db.refresh(follow_up)
    except Exception:
        db.rollback()
        raise

    return follow_up


@router.post(
    "/{lead_id}/follow-ups/{follow_up_id}/send",
    response_model=FollowUpMessageHistory,
)
def send_follow_up(
    lead_id: int,
    follow_up_id: int,
    db: Session = Depends(get_db),
):
    """Simulate sending an approved follow-up. No external message is sent."""

    follow_up = (
        db.query(FollowUpMessageModel)
        .filter(
            FollowUpMessageModel.id == follow_up_id,
            FollowUpMessageModel.lead_id == lead_id,
        )
        .first()
    )

    if not follow_up:
        raise HTTPException(status_code=404, detail="Follow-up message not found.")

    current_status = (follow_up.status or FollowUpStatus.GENERATED.value).lower().strip()

    if current_status != FollowUpStatus.APPROVED.value:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Follow-up cannot be sent while status is '{current_status}'. "
                "Only approved follow-ups can be sent."
            ),
        )

    follow_up.status = FollowUpStatus.SENT.value
    follow_up.sent_at = datetime.utcnow()

    try:
        db.commit()
        db.refresh(follow_up)
    except Exception:
        db.rollback()
        raise

    return follow_up


@router.post(
    "/{lead_id}/follow-ups/{follow_up_id}/reply",
    response_model=FollowUpReplyResponse,
)
def record_follow_up_reply(
    lead_id: int,
    follow_up_id: int,
    payload: FollowUpReplyRequest,
    db: Session = Depends(get_db),
):
    """Record a customer reply to a sent follow-up."""

    follow_up = (
        db.query(FollowUpMessageModel)
        .filter(
            FollowUpMessageModel.id == follow_up_id,
            FollowUpMessageModel.lead_id == lead_id,
        )
        .first()
    )

    if not follow_up:
        raise HTTPException(status_code=404, detail="Follow-up message not found.")

    current_status = (follow_up.status or FollowUpStatus.GENERATED.value).lower().strip()

    if current_status != FollowUpStatus.SENT.value:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Reply cannot be recorded while follow-up status is '{current_status}'. "
                "Only sent follow-ups can receive a reply."
            ),
        )

    if not follow_up.conversation_id:
        raise HTTPException(
            status_code=400,
            detail="Cannot record reply because the follow-up is not associated with a conversation.",
        )

    reply_text = payload.message.strip()
    if not reply_text:
        raise HTTPException(status_code=400, detail="Reply message cannot be empty.")

    reply_message = Message(
        conversation_id=follow_up.conversation_id,
        direction="inbound",
        content=reply_text,
    )

    db.add(reply_message)
    follow_up.status = FollowUpStatus.REPLIED.value

    try:
        db.commit()
        db.refresh(reply_message)
        db.refresh(follow_up)
    except Exception:
        db.rollback()
        raise

    follow_up_response = FollowUpMessageHistory.model_validate(follow_up)

    return FollowUpReplyResponse(
        follow_up=follow_up_response,
        reply_message_id=reply_message.id,
        reply=reply_text,
        status=FollowUpStatus.REPLIED,
    )




@router.patch(
    "/{lead_id}/status",
    response_model=LeadResponse,
)
def update_lead_status(
    lead_id: int,
    status_data: LeadStatusUpdate,
    db: Session = Depends(get_db),
):
    lead = (
        db.query(Lead)
        .filter(Lead.id == lead_id)
        .first()
    )

    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found.",
        )

    current_status = LeadStatus(lead.status)
    requested_status = status_data.status

    # Same status is a harmless no-op.
    if current_status == requested_status:
        return lead

    allowed_statuses = ALLOWED_STATUS_TRANSITIONS.get(
        current_status,
        set(),
    )

    if requested_status not in allowed_statuses:
        allowed_values = sorted(
            status.value
            for status in allowed_statuses
        )

        if allowed_values:
            detail = (
                f"Invalid lifecycle transition: "
                f"{current_status.value} -> "
                f"{requested_status.value}. "
                f"Allowed next statuses: "
                f"{', '.join(allowed_values)}."
            )
        else:
            detail = (
                f"Lead with status "
                f"'{current_status.value}' "
                f"cannot transition to another status."
            )

        raise HTTPException(
            status_code=400,
            detail=detail,
        )

    lead.status = requested_status.value

    try:
        db.commit()
        db.refresh(lead)
    except Exception:
        db.rollback()
        raise

    return lead

@router.get(
    "/{lead_id}/follow-ups",
    response_model=list[FollowUpMessageHistory],
)
def get_follow_up_history(
    lead_id: int,
    db: Session = Depends(get_db),
):
    """
    Return all generated follow-ups for a lead.

    Follow-ups are returned newest first.
    """

    lead = (
        db.query(Lead)
        .filter(Lead.id == lead_id)
        .first()
    )

    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found.",
        )

    follow_ups = (
        db.query(FollowUpMessageModel)
        .filter(
            FollowUpMessageModel.lead_id == lead_id
        )
        .order_by(
            FollowUpMessageModel.created_at.desc(),
            FollowUpMessageModel.id.desc(),
        )
        .all()
    )

    return follow_ups

@router.get(
    "/{lead_id}",
    response_model=LeadResponse,
)
def get_lead(
    lead_id: int,
    db: Session = Depends(get_db),
):
    lead = (
        db.query(Lead)
        .filter(Lead.id == lead_id)
        .first()
    )

    if not lead:
        raise HTTPException(
            status_code=404,
            detail="Lead not found.",
        )

    return lead
