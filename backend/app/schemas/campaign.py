from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class CampaignCreate(BaseModel):
    company_id: int
    name: str = Field(min_length=2, max_length=255)

    platform: str = Field(
        min_length=2,
        max_length=50,
    )

    external_campaign_id: str | None = None
    campaign_type: str | None = None
    status: str = "draft"

    start_date: date | None = None
    end_date: date | None = None

    budget: float | None = Field(
        default=None,
        ge=0,
    )

    description: str | None = None


class CampaignResponse(BaseModel):
    id: int
    company_id: int
    name: str
    platform: str
    external_campaign_id: str | None
    campaign_type: str | None
    status: str
    start_date: date | None
    end_date: date | None
    budget: float | None
    description: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)