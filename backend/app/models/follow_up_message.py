from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


class FollowUpMessage(Base):
    """
    Stores AI-generated follow-up messages for leads.

    Messages are persisted with status='generated' initially.
    They are not sent automatically. This allows a future workflow
    such as generated -> approved -> sent -> replied -> converted.
    """

    __tablename__ = "follow_up_messages"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
    )

    lead_id: Mapped[int] = mapped_column(
        ForeignKey("leads.id"),
        nullable=False,
        index=True,
    )

    conversation_id: Mapped[int | None] = mapped_column(
        ForeignKey("conversations.id"),
        nullable=True,
        index=True,
    )

    message: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    channel: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    tone: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    call_to_action: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    reason: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    confidence: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    # Follow-up execution lifecycle:
    # generated -> approved -> sent -> replied -> converted
    # cancelled can be used when a follow-up should no longer be sent.
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="generated",
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow,
        nullable=False,
        index=True,
    )

    sent_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
        index=True,
    )

    lead = relationship(
        "Lead",
        back_populates="follow_up_messages",
    )

    conversation = relationship(
        "Conversation",
        back_populates="follow_up_messages",
    )