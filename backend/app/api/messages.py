from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.conversation import Conversation
from app.models.message import Message
from app.schemas.message import (
    MessageCreate,
    MessageResponse,
)


router = APIRouter(
    prefix="/api/messages",
    tags=["Messages"],
)


@router.post(
    "/",
    response_model=MessageResponse,
)
def create_message(
    message_data: MessageCreate,
    db: Session = Depends(get_db),
):
    # ---------------------------------------------------------
    # 1. Verify conversation exists
    # ---------------------------------------------------------

    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.id
            == message_data.conversation_id
        )
        .first()
    )

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found.",
        )

    # ---------------------------------------------------------
    # 2. Idempotency check
    #
    # If the external platform sends the same message again,
    # do not create another database record.
    #
    # external_message_id is optional because internally
    # generated messages may not have one.
    # ---------------------------------------------------------

    if message_data.external_message_id:
        existing_message = (
            db.query(Message)
            .filter(
                Message.conversation_id
                == message_data.conversation_id,
                Message.external_message_id
                == message_data.external_message_id,
            )
            .first()
        )

        if existing_message:
            return existing_message

    # ---------------------------------------------------------
    # 3. Create new message
    # ---------------------------------------------------------

    message = Message(
        **message_data.model_dump()
    )

    db.add(message)

    try:
        db.commit()
        db.refresh(message)

    except Exception:
        db.rollback()
        raise

    return message


@router.get(
    "/conversation/{conversation_id}",
    response_model=list[MessageResponse],
)
def get_conversation_messages(
    conversation_id: int,
    db: Session = Depends(get_db),
):
    # ---------------------------------------------------------
    # 1. Verify conversation exists
    # ---------------------------------------------------------

    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.id == conversation_id
        )
        .first()
    )

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found.",
        )

    # ---------------------------------------------------------
    # 2. Return conversation messages
    # ---------------------------------------------------------

    return (
        db.query(Message)
        .filter(
            Message.conversation_id
            == conversation_id
        )
        .order_by(
            Message.created_at.asc(),
            Message.id.asc(),
        )
        .all()
    )


@router.get(
    "/{message_id}",
    response_model=MessageResponse,
)
def get_message(
    message_id: int,
    db: Session = Depends(get_db),
):
    message = (
        db.query(Message)
        .filter(
            Message.id == message_id
        )
        .first()
    )

    if not message:
        raise HTTPException(
            status_code=404,
            detail="Message not found.",
        )

    return message