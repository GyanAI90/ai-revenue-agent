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
    db.commit()
    db.refresh(conversation)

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