from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class MessageCreate(BaseModel):
    conversation_id: int

    direction: str = Field(
        min_length=2,
        max_length=20,
    )

    message_type: str = Field(
        default="text",
        min_length=2,
        max_length=30,
    )

    content: str = Field(
        min_length=1,
    )

    external_message_id: str | None = None

    status: str = "received"


class MessageResponse(BaseModel):
    id: int
    conversation_id: int

    direction: str
    message_type: str
    content: str

    external_message_id: str | None

    status: str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
    )