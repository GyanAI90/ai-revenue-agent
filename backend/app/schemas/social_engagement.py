from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SocialEngagementCreate(BaseModel):
    social_post_id: int
    campaign_id: int | None = None

    platform: str = Field(
        min_length=2,
        max_length=50,
    )

    engagement_type: str = Field(
        min_length=2,
        max_length=30,
    )

    external_engagement_id: str | None = None

    customer_name: str | None = Field(
        default=None,
        max_length=150,
    )

    customer_phone: str | None = Field(
        default=None,
        max_length=30,
    )

    customer_external_id: str | None = None

    content: str | None = None


class SocialEngagementResponse(BaseModel):
    id: int
    social_post_id: int
    campaign_id: int | None

    platform: str
    engagement_type: str

    external_engagement_id: str | None

    customer_name: str | None
    customer_phone: str | None
    customer_external_id: str | None

    content: str | None

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )