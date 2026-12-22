from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ConversationCreate(BaseModel):
    provider: str = Field(
        min_length=2,
        max_length=50,
    )

    external_conversation_id: str | None = None

    lead_id: int | None = None
    campaign_id: int | None = None

    social_account_id: int | None = None
    social_post_id: int | None = None

    customer_name: str | None = Field(
        default=None,
        max_length=150,
    )

    customer_phone: str | None = Field(
        default=None,
        max_length=30,
    )

    customer_external_id: str | None = None

    status: str = "active"

    industry: str = Field(
    default="real_estate",
    min_length=2,
    max_length=50,
    )


class ConversationResponse(BaseModel):
    id: int

    lead_id: int | None
    industry: str
    campaign_id: int | None

    social_account_id: int | None
    social_post_id: int | None

    provider: str
    external_conversation_id: str | None

    customer_name: str | None
    customer_phone: str | None
    customer_external_id: str | None

    status: str

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )