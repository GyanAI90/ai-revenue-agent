from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.qualification import (
    LeadQualificationRequest,
)
from app.services.qualification_service import (
    QualificationService,
)


router = APIRouter(
    prefix="/api/qualification",
    tags=["AI Qualification"],
)


@router.post("/")
def qualify_lead(
    request: LeadQualificationRequest,
    db: Session = Depends(get_db),
):
    service = QualificationService()

    try:
        lead = service.qualify_and_create_lead(
            db=db,
            name=request.name,
            message=request.message,
            industry=request.industry,
            phone=request.phone,
            email=request.email,
            source=request.source,
            campaign=request.campaign,
            campaign_id=request.campaign_id,
            attribution_data=request.attribution_data,
        )

        return {
            "success": True,
            "lead_id": lead.id,
            "name": lead.name,
            "industry": lead.industry,
            "campaign_id": lead.campaign_id,
            "campaign": lead.campaign,
            "source": lead.source,
            "attribution_data": lead.attribution_data,
            "budget": lead.budget,
            "location": lead.location,
            "requirement": lead.requirement,
            "timeline": lead.timeline,
            "intent": lead.intent,
            "qualification_data": lead.qualification_data,
            "qualification_confidence": (
                lead.qualification_confidence
            ),
            "score": lead.score,
            "status": lead.status,
            "score_reasons": lead.score_reasons,
        }

    except ValueError as exc:
        message = str(exc)

        if "not found" in message.lower():
            raise HTTPException(
                status_code=404,
                detail=message,
            )

        raise HTTPException(
            status_code=400,
            detail=message,
        )