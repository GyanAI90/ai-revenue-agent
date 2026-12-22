from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.campaign_metric import (
    CampaignMetricCreate,
    CampaignMetricResponse,
)
from app.services.campaign_service import CampaignService


router = APIRouter(
    prefix="/api/campaigns",
    tags=["Campaign Analytics"],
)


@router.post(
    "/{campaign_id}/metrics",
    response_model=CampaignMetricResponse,
)
def create_campaign_metric(
    campaign_id: int,
    metric_data: CampaignMetricCreate,
    db: Session = Depends(get_db),
):
    # Make sure URL campaign_id and body campaign_id
    # cannot accidentally refer to different campaigns.
    if metric_data.campaign_id != campaign_id:
        raise HTTPException(
            status_code=400,
            detail=(
                "campaign_id in the URL and request body "
                "must match."
            ),
        )

    try:
        return CampaignService.create_metric(
            db=db,
            campaign_id=campaign_id,
            metric_data=metric_data,
        )

    except ValueError as exc:
        message = str(exc)

        if "not found" in message.lower():
            raise HTTPException(
                status_code=404,
                detail=message,
            )

        raise HTTPException(
            status_code=409,
            detail=message,
        )


@router.get(
    "/{campaign_id}/metrics",
    response_model=list[CampaignMetricResponse],
)
def get_campaign_metrics(
    campaign_id: int,
    db: Session = Depends(get_db),
):
    try:
        return CampaignService.get_metrics(
            db=db,
            campaign_id=campaign_id,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )


@router.get(
    "/{campaign_id}/analytics",
)
def get_campaign_analytics(
    campaign_id: int,
    db: Session = Depends(get_db),
):
    try:
        return CampaignService.get_campaign_analytics(
            db=db,
            campaign_id=campaign_id,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        )