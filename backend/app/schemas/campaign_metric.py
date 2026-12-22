from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class CampaignMetricCreate(BaseModel):
    campaign_id: int
    date: date

    impressions: int = Field(default=0, ge=0)
    reach: int = Field(default=0, ge=0)
    clicks: int = Field(default=0, ge=0)
    leads: int = Field(default=0, ge=0)

    spend: float = Field(default=0, ge=0)

    conversions: int = Field(default=0, ge=0)
    conversion_value: float = Field(default=0, ge=0)


class CampaignMetricResponse(BaseModel):
    id: int
    campaign_id: int
    date: date

    impressions: int
    reach: int
    clicks: int
    leads: int

    spend: float

    conversions: int
    conversion_value: float

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)