from enum import Enum
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class NextBestAction(str, Enum):
    NO_ACTION = "no_action"
    QUALIFY = "qualify"
    FOLLOW_UP = "follow_up"
    CALL = "call"
    CHECK_AVAILABILITY = "check_availability"
    WAIT_FOR_REPLY = "wait_for_reply"
    MARK_LOST = "mark_lost"


class WorkQueueItem(BaseModel):
    lead_id: int
    lead_name: str
    industry: str
    classification: str
    score: int
    lead_status: str
    priority: str
    priority_score: int
    recommended_action: NextBestAction
    reason: str
    phone_available: bool
    latest_follow_up_status: str | None = None
    latest_follow_up_created_at: datetime | None = None
    latest_follow_up_sent_at: datetime | None = None
    latest_customer_reply_at: datetime | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class WorkQueueResponse(BaseModel):
    total: int
    high_priority: int
    items: list[WorkQueueItem]


class NextBestActionResponse(BaseModel):
    lead_id: int
    recommended_action: NextBestAction
    priority: str
    priority_score: int
    reason: str
    phone_available: bool
    latest_follow_up_status: str | None = None
    latest_customer_reply_at: datetime | None = None
