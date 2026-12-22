from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.company import Company
from app.models.social_account import SocialAccount
from app.schemas.social_account import (
    SocialAccountCreate,
    SocialAccountResponse,
)


router = APIRouter(
    prefix="/api/social/accounts",
    tags=["Social Accounts"],
)


@router.post(
    "/",
    response_model=SocialAccountResponse,
)
def create_social_account(
    account_data: SocialAccountCreate,
    db: Session = Depends(get_db),
):
    company = (
        db.query(Company)
        .filter(
            Company.id == account_data.company_id
        )
        .first()
    )

    if not company:
        raise HTTPException(
            status_code=404,
            detail="Company not found.",
        )

    account = SocialAccount(
        **account_data.model_dump()
    )

    db.add(account)
    db.commit()
    db.refresh(account)

    return account


@router.get(
    "/",
    response_model=list[SocialAccountResponse],
)
def get_social_accounts(
    db: Session = Depends(get_db),
):
    return (
        db.query(SocialAccount)
        .order_by(
            SocialAccount.created_at.desc()
        )
        .all()
    )


@router.get(
    "/{account_id}",
    response_model=SocialAccountResponse,
)
def get_social_account(
    account_id: int,
    db: Session = Depends(get_db),
):
    account = (
        db.query(SocialAccount)
        .filter(
            SocialAccount.id == account_id
        )
        .first()
    )

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Social account not found.",
        )

    return account