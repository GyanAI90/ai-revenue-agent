from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.work_queue import NextBestAction


class AgentWorkflowResponse(BaseModel):
    lead_id: int
    score: int | None = None
    classification: str | None = None
    recommended_action: NextBestAction | None = None
    priority: str | None = None
    priority_score: int | None = None
    reason: str | None = None
    action_status: str | None = None
    follow_up_generated: bool = False
    follow_up_id: int | None = None
    follow_up_status: str | None = None
    requires_human_approval: bool = False
    errors: list[str] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
