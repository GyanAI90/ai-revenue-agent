from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class SocialAccountCreate(BaseModel):
    company_id: int
    platform: str = Field(min_length=2, max_length=50)
    account_name: str = Field(min_length=1, max_length=255)
    external_account_id: str | None = None
    status: str = "active"


class SocialAccountResponse(BaseModel):
    id: int
    company_id: int
    platform: str
    account_name: str
    external_account_id: str | None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)