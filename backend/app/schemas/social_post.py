from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class SocialPostCreate(BaseModel):
    social_account_id: int
    campaign_id: int | None = None

    platform: str = Field(
        min_length=2,
        max_length=50,
    )

    post_type: str = Field(
        default="post",
        min_length=2,
        max_length=50,
    )

    title: str | None = Field(
        default=None,
        max_length=255,
    )

    content: str = Field(
        min_length=1,
    )

    media_url: str | None = None

    status: str = "draft"

    scheduled_at: datetime | None = None


class SocialPostResponse(BaseModel):
    id: int
    social_account_id: int
    campaign_id: int | None

    platform: str
    post_type: str
    title: str | None
    content: str
    media_url: str | None

    status: str

    scheduled_at: datetime | None
    published_at: datetime | None

    external_post_id: str | None

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)