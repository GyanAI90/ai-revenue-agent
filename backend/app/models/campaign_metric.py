from datetime import date as date_type, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class CampaignMetric(Base):
    __tablename__ = "campaign_metrics"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    campaign_id: Mapped[int] = mapped_column(
        ForeignKey("campaigns.id"),
        nullable=False,
        index=True,
    )

    date: Mapped[date_type] = mapped_column(
        Date,
        nullable=False,
        index=True,
    )

    impressions: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    reach: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    clicks: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    leads: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    spend: Mapped[float] = mapped_column(
        Float,
        default=0,
        nullable=False,
    )

    conversions: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    conversion_value: Mapped[float] = mapped_column(
        Float,
        default=0,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )