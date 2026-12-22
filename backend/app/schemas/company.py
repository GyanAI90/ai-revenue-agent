from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CompanyCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    industry: str = "real_estate"
    email: str | None = None
    phone: str | None = None
    website: str | None = None
    description: str | None = None


class CompanyResponse(BaseModel):
    id: int
    name: str
    industry: str
    email: str | None
    phone: str | None
    website: str | None
    description: str | None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)