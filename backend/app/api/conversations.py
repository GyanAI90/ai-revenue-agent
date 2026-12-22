from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.campaign import Campaign
from app.models.conversation import Conversation
from app.models.social_account import SocialAccount
from app.models.social_post import SocialPost
from app.schemas.conversation import (
    ConversationCreate,
    ConversationResponse,
)
from app.services.conversation_qualification_service import (
    ConversationQualificationService,
)
from app.industries import get_industry_profile


router = APIRouter(
    prefix="/api/conversations",
    tags=["Conversations"],
)


@router.post(
    "/",
    response_model=ConversationResponse,
)
def create_conversation(
    conversation_data: ConversationCreate,
    db: Session = Depends(get_db),
):
    # ---------------------------------------------------------
    # Validate industry
    # ---------------------------------------------------------

    try:
        get_industry_profile(
            conversation_data.industry
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    # ---------------------------------------------------------
    # Validate campaign
    # ---------------------------------------------------------

    if conversation_data.campaign_id is not None:

        campaign = (
            db.query(Campaign)
            .filter(
                Campaign.id
                == conversation_data.campaign_id
            )
            .first()
        )

        if not campaign:
            raise HTTPException(
                status_code=404,
                detail="Campaign not found.",
            )

    # ---------------------------------------------------------
    # Validate social account
    # ---------------------------------------------------------

    if conversation_data.social_account_id is not None:

        account = (
            db.query(SocialAccount)
            .filter(
                SocialAccount.id
                == conversation_data.social_account_id
            )
            .first()
        )

        if not account:
            raise HTTPException(
                status_code=404,
                detail="Social account not found.",
            )

    # ---------------------------------------------------------
    # Validate social post
    # ---------------------------------------------------------

    if conversation_data.social_post_id is not None:

        post = (
            db.query(SocialPost)
            .filter(
                SocialPost.id
                == conversation_data.social_post_id
            )
            .first()
        )

        if not post:
            raise HTTPException(
                status_code=404,
                detail="Social post not found.",
            )

        # If campaign was not supplied, inherit from post.
        if (
            conversation_data.campaign_id is None
            and post.campaign_id is not None
        ):
            conversation_data.campaign_id = (
                post.campaign_id
            )

    # ---------------------------------------------------------
    # Create conversation
    # ---------------------------------------------------------

    conversation = Conversation(
        **conversation_data.model_dump()
    )

    db.add(conversation)

    try:
        db.commit()
        db.refresh(conversation)

    except Exception:
        db.rollback()
        raise

    return conversation


@router.get(
    "/",
    response_model=list[ConversationResponse],
)
def get_conversations(
    db: Session = Depends(get_db),
):
    return (
        db.query(Conversation)
        .order_by(
            Conversation.created_at.desc()
        )
        .all()
    )


@router.get(
    "/{conversation_id}",
    response_model=ConversationResponse,
)
def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
):
    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.id
            == conversation_id
        )
        .first()
    )

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found.",
        )

    return conversation


@router.post(
    "/{conversation_id}/qualify",
)
def qualify_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
):
    try:
        lead = (
            ConversationQualificationService
            .qualify_conversation(
                db=db,
                conversation_id=conversation_id,
            )
        )

        return {
            "success": True,
            "conversation_id": conversation_id,
            "lead_id": lead.id,
            "name": lead.name,
            "industry": lead.industry,
            "campaign_id": lead.campaign_id,
            "campaign": lead.campaign,
            "source": lead.source,
            "attribution_data": lead.attribution_data,
            "budget": lead.budget,
            "location": lead.location,
            "requirement": lead.requirement,
            "timeline": lead.timeline,
            "intent": lead.intent,
            "qualification_data": (
                lead.qualification_data
            ),
            "qualification_confidence": (
                lead.qualification_confidence
            ),
            "score": lead.score,
            "classification": lead.classification,
            "status": lead.status,
            "score_reasons": lead.score_reasons,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )