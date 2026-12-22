from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class ConversionCreate(BaseModel):
    lead_id: int

    campaign_id: int | None = None

    conversion_type: str = Field(
        min_length=2,
        max_length=100,
    )

    status: str = "completed"

    conversion_date: date

    amount: float = Field(
        default=0,
        ge=0,
    )

    currency: str = Field(
        default="INR",
        min_length=3,
        max_length=10,
    )

    product_service: str | None = None

    notes: str | None = None


class ConversionResponse(BaseModel):
    id: int

    lead_id: int
    campaign_id: int | None

    conversion_type: str
    status: str

    conversion_date: date

    amount: float
    currency: str

    product_service: str | None
    notes: str | None

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )