from app.models.conversation import Conversation
from app.models.follow_up_message import FollowUpMessage
from app.models.lead import Lead
from app.models.message import Message
from app.services.next_best_action_service import build_next_best_action


def get_lead_context(db, lead: Lead):
    conversations = (
        db.query(Conversation)
        .filter(Conversation.lead_id == lead.id)
        .order_by(Conversation.created_at.desc(), Conversation.id.desc())
        .all()
    )

    latest_follow_up = (
        db.query(FollowUpMessage)
        .filter(FollowUpMessage.lead_id == lead.id)
        .order_by(FollowUpMessage.created_at.desc(), FollowUpMessage.id.desc())
        .first()
    )

    latest_customer_reply = None
    conversation_ids = [conversation.id for conversation in conversations]
    if conversation_ids:
        latest_customer_reply = (
            db.query(Message)
            .filter(
                Message.conversation_id.in_(conversation_ids),
                Message.direction.in_(["inbound", "customer"]),
            )
            .order_by(Message.created_at.desc(), Message.id.desc())
            .first()
        )

    return latest_follow_up, latest_customer_reply


def build_work_queue_item(db, lead: Lead) -> dict:
    latest_follow_up, latest_customer_reply = get_lead_context(db, lead)
    decision = build_next_best_action(
        lead,
        latest_follow_up,
        latest_customer_reply,
    )

    return {
        "lead_id": lead.id,
        "lead_name": lead.name,
        "industry": lead.industry,
        "classification": lead.classification,
        "score": lead.score,
        "lead_status": lead.status,
        "priority": decision["priority"],
        "priority_score": decision["priority_score"],
        "recommended_action": decision["recommended_action"],
        "reason": decision["reason"],
        "phone_available": bool(lead.phone and lead.phone.strip()),
        "latest_follow_up_status": (
            latest_follow_up.status if latest_follow_up else None
        ),
        "latest_follow_up_created_at": (
            latest_follow_up.created_at if latest_follow_up else None
        ),
        "latest_follow_up_sent_at": (
            latest_follow_up.sent_at if latest_follow_up else None
        ),
        "latest_customer_reply_at": (
            latest_customer_reply.created_at if latest_customer_reply else None
        ),
        "created_at": lead.created_at,
        "updated_at": lead.updated_at,
    }
