from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.campaign import Campaign
from app.models.social_account import SocialAccount
from app.models.social_post import SocialPost
from app.schemas.social_post import (
    SocialPostCreate,
    SocialPostResponse,
)


router = APIRouter(
    prefix="/api/social/posts",
    tags=["Social Posts"],
)


@router.post(
    "/",
    response_model=SocialPostResponse,
)
def create_social_post(
    post_data: SocialPostCreate,
    db: Session = Depends(get_db),
):
    account = (
        db.query(SocialAccount)
        .filter(
            SocialAccount.id
            == post_data.social_account_id
        )
        .first()
    )

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Social account not found.",
        )

    if post_data.campaign_id is not None:
        campaign = (
            db.query(Campaign)
            .filter(
                Campaign.id
                == post_data.campaign_id
            )
            .first()
        )

        if not campaign:
            raise HTTPException(
                status_code=404,
                detail="Campaign not found.",
            )

    if post_data.platform.lower() != account.platform.lower():
        raise HTTPException(
            status_code=400,
            detail=(
                "Post platform must match "
                "the social account platform."
            ),
        )

    post = SocialPost(
        **post_data.model_dump()
    )

    db.add(post)
    db.commit()
    db.refresh(post)

    return post


@router.get(
    "/",
    response_model=list[SocialPostResponse],
)
def get_social_posts(
    db: Session = Depends(get_db),
):
    return (
        db.query(SocialPost)
        .order_by(
            SocialPost.created_at.desc()
        )
        .all()
    )


@router.get(
    "/{post_id}",
    response_model=SocialPostResponse,
)
def get_social_post(
    post_id: int,
    db: Session = Depends(get_db),
):
    post = (
        db.query(SocialPost)
        .filter(
            SocialPost.id == post_id
        )
        .first()
    )

    if not post:
        raise HTTPException(
            status_code=404,
            detail="Social post not found.",
        )

    return post


@router.post(
    "/{post_id}/publish",
    response_model=SocialPostResponse,
)
def publish_social_post(
    post_id: int,
    db: Session = Depends(get_db),
):
    post = (
        db.query(SocialPost)
        .filter(
            SocialPost.id == post_id
        )
        .first()
    )

    if not post:
        raise HTTPException(
            status_code=404,
            detail="Social post not found.",
        )

    post.status = "published"
    post.published_at = datetime.utcnow()

    db.commit()
    db.refresh(post)

    return post