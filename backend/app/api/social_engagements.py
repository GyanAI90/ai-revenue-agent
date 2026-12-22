from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.campaign import Campaign
from app.models.social_engagement import SocialEngagement
from app.models.social_post import SocialPost
from app.schemas.social_engagement import (
    SocialEngagementCreate,
    SocialEngagementResponse,
)


router = APIRouter(
    prefix="/api/social/engagements",
    tags=["Social Engagements"],
)


@router.post(
    "/",
    response_model=SocialEngagementResponse,
)
def create_social_engagement(
    engagement_data: SocialEngagementCreate,
    db: Session = Depends(get_db),
):
    # ---------------------------------------------------------
    # Validate social post
    # ---------------------------------------------------------

    post = (
        db.query(SocialPost)
        .filter(
            SocialPost.id
            == engagement_data.social_post_id
        )
        .first()
    )

    if not post:
        raise HTTPException(
            status_code=404,
            detail="Social post not found.",
        )

    # ---------------------------------------------------------
    # Validate campaign
    # ---------------------------------------------------------

    campaign_id = engagement_data.campaign_id

    if campaign_id is None:
        campaign_id = post.campaign_id

    if campaign_id is not None:
        campaign = (
            db.query(Campaign)
            .filter(
                Campaign.id == campaign_id
            )
            .first()
        )

        if not campaign:
            raise HTTPException(
                status_code=404,
                detail="Campaign not found.",
            )

    # ---------------------------------------------------------
    # Validate platform
    # ---------------------------------------------------------

    if (
        engagement_data.platform.lower()
        != post.platform.lower()
    ):
        raise HTTPException(
            status_code=400,
            detail=(
                "Engagement platform must match "
                "the social post platform."
            ),
        )

    # ---------------------------------------------------------
    # Create engagement
    # ---------------------------------------------------------

    engagement = SocialEngagement(
        social_post_id=engagement_data.social_post_id,
        campaign_id=campaign_id,
        platform=engagement_data.platform,
        engagement_type=engagement_data.engagement_type,
        external_engagement_id=(
            engagement_data.external_engagement_id
        ),
        customer_name=engagement_data.customer_name,
        customer_phone=engagement_data.customer_phone,
        customer_external_id=(
            engagement_data.customer_external_id
        ),
        content=engagement_data.content,
    )

    db.add(engagement)
    db.commit()
    db.refresh(engagement)

    return engagement


@router.get(
    "/",
    response_model=list[SocialEngagementResponse],
)
def get_social_engagements(
    db: Session = Depends(get_db),
):
    return (
        db.query(SocialEngagement)
        .order_by(
            SocialEngagement.created_at.desc()
        )
        .all()
    )


@router.get(
    "/{engagement_id}",
    response_model=SocialEngagementResponse,
)
def get_social_engagement(
    engagement_id: int,
    db: Session = Depends(get_db),
):
    engagement = (
        db.query(SocialEngagement)
        .filter(
            SocialEngagement.id
            == engagement_id
        )
        .first()
    )

    if not engagement:
        raise HTTPException(
            status_code=404,
            detail="Social engagement not found.",
        )

    return engagement