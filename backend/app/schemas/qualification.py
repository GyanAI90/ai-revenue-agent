from typing import Any

from pydantic import BaseModel, Field


class LeadQualification(BaseModel):
    industry: str
    budget: str | None = None
    location: str | None = None
    requirement: str | None = None
    timeline: str | None = None
    intent: str | None = None
    qualification_data: dict[str, Any] = Field(default_factory=dict)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class QualificationRequest(BaseModel):
    name: str
    phone: str | None = None
    email: str | None = None
    industry: str
    source: str | None = None
    campaign: str | None = None
    message: str = Field(min_length=1)


class QualificationResponse(BaseModel):
    lead_id: int
    name: str
    industry: str

    budget: str | None = None
    location: str | None = None
    requirement: str | None = None
    timeline: str | None = None
    intent: str | None = None

    qualification_data: dict[str, Any] = Field(
        default_factory=dict
    )

    confidence: float

    score: int
    classification: str
    score_reasons: list[str]

class LeadQualificationRequest(BaseModel):
    name: str = Field(min_length=1, max_length=150)

    message: str = Field(
        min_length=1,
        description="Customer enquiry or conversation message.",
    )

    industry: str = Field(
        default="real_estate",
        min_length=2,
        max_length=50,
    )

    phone: str | None = None
    email: str | None = None

    source: str | None = None

    campaign: str | None = None

    campaign_id: int | None = None

    attribution_data: dict[str, Any] | None = None