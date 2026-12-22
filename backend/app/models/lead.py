from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


class Lead(Base):
    __tablename__ = "leads"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    phone: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    email: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    industry: Mapped[str] = mapped_column(
        String(50),
        default="real_estate",
        nullable=False,
        index=True,
    )

    # Campaign attribution
    campaign_id: Mapped[int | None] = mapped_column(
        ForeignKey("campaigns.id"),
        nullable=True,
        index=True,
    )

    source: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    campaign: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    # Detailed attribution information.
    #
    # Example:
    # {
    #   "platform": "facebook",
    #   "campaign_id": "META-123",
    #   "campaign_name": "Gurgaon 3BHK",
    #   "ad_set_id": "ADSET-123",
    #   "ad_id": "AD-456",
    #   "medium": "paid_social",
    #   "entry_point": "click_to_whatsapp"
    # }
    attribution_data: Mapped[dict[str, Any] | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    budget: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    location: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    requirement: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    timeline: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    qualification_data: Mapped[dict[str, Any] | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    # Sales lifecycle status.
    #
    # Examples:
    # new
    # contacted
    # follow_up
    # converted
    # lost
    status: Mapped[str] = mapped_column(
        String(30),
        default="new",
        nullable=False,
    )

    # AI qualification classification.
    #
    # Examples:
    # hot
    # warm
    # nurture
    # low
    classification: Mapped[str] = mapped_column(
        String(20),
        default="low",
        nullable=False,
    )

    # AI qualification score.
    score: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    qualification_confidence: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    score_reasons: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    intent: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    follow_up_messages = relationship(
    "FollowUpMessage",
    back_populates="lead",
    cascade="all, delete-orphan",
     )

    