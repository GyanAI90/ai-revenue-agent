from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class IndustryType(str, Enum):
    REAL_ESTATE = "real_estate"
    MEDICAL = "medical"


class LeadBase(BaseModel):
    name: str
    phone: str | None = None
    email: str | None = None

    industry: IndustryType = IndustryType.REAL_ESTATE

    campaign_id: int | None = None

    source: str | None = None
    campaign: str | None = None

    attribution_data: dict[str, Any] | None = Field(
        default=None
    )

    budget: str | None = None
    location: str | None = None
    requirement: str | None = None
    timeline: str | None = None

    qualification_data: dict[str, Any] | None = Field(
        default=None
    )


class LeadCreate(LeadBase):
    pass

class LeadStatus(str, Enum):
    NEW = "new"
    CONTACTED = "contacted"
    FOLLOW_UP = "follow_up"
    CONVERTED = "converted"
    LOST = "lost"


class LeadClassification(str, Enum):
    HOT = "hot"
    WARM = "warm"
    NURTURE = "nurture"
    LOW = "low"

class LeadStatusUpdate(BaseModel):
    status: LeadStatus

class LeadResponse(LeadBase):
    id: int
    status: LeadStatus
    classification: LeadClassification
    score: int
    score_reasons: str | None
    intent: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )

class LeadClassificationSummary(BaseModel):
    hot: int = 0
    warm: int = 0
    nurture: int = 0
    low: int = 0


class LeadStatusSummary(BaseModel):
    new: int = 0
    contacted: int = 0
    follow_up: int = 0
    converted: int = 0
    lost: int = 0


class LeadDashboardSummary(BaseModel):
    total_leads: int
    classifications: LeadClassificationSummary
    statuses: LeadStatusSummary
    industries: dict[str, int]
    sources: dict[str, int]
    conversion_rate: float

class FollowUpMessage(BaseModel):
    message: str
    channel: str
    tone: str
    call_to_action: str
    reason: str
    confidence: float


class FollowUpMessageHistory(FollowUpMessage):
    """Persisted follow-up message returned by the history API."""

    id: int
    lead_id: int
    conversation_id: int | None = None
    status: str
    created_at: datetime
    sent_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class FollowUpStatus(str, Enum):
    GENERATED = "generated"
    APPROVED = "approved"
    SENT = "sent"
    REPLIED = "replied"
    CONVERTED = "converted"
    CANCELLED = "cancelled"


class FollowUpStatusUpdate(BaseModel):
    """Request schema for updating follow-up lifecycle status."""

    status: FollowUpStatus


class FollowUpReplyRequest(BaseModel):
    """Customer reply received for a sent follow-up."""

    message: str = Field(..., min_length=1, max_length=5000)


class FollowUpReplyResponse(BaseModel):
    """Response returned after recording a customer reply."""

    follow_up: FollowUpMessageHistory
    reply_message_id: int
    reply: str
    status: FollowUpStatus
