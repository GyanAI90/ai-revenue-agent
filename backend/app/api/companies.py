from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.company import Company
from app.schemas.company import CompanyCreate, CompanyResponse


router = APIRouter(
    prefix="/api/companies",
    tags=["Companies"],
)


@router.post(
    "/",
    response_model=CompanyResponse,
)
def create_company(
    company_data: CompanyCreate,
    db: Session = Depends(get_db),
):
    existing = (
        db.query(Company)
        .filter(Company.name == company_data.name)
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Company with this name already exists.",
        )

    company = Company(
        **company_data.model_dump()
    )

    db.add(company)
    db.commit()
    db.refresh(company)

    return company


@router.get(
    "/",
    response_model=list[CompanyResponse],
)
def get_companies(
    db: Session = Depends(get_db),
):
    return (
        db.query(Company)
        .order_by(Company.created_at.desc())
        .all()
    )


@router.get(
    "/{company_id}",
    response_model=CompanyResponse,
)
def get_company(
    company_id: int,
    db: Session = Depends(get_db),
):
    company = (
        db.query(Company)
        .filter(Company.id == company_id)
        .first()
    )

    if not company:
        raise HTTPException(
            status_code=404,
            detail="Company not found.",
        )

    return company