import time
from typing import Any

from sqlalchemy.orm import Session

from app.agents.lead_qualification_agent import LeadQualificationAgent
from app.models.ai_execution import AIExecution
from app.models.campaign import Campaign
from app.models.lead import Lead
from app.services.scoring_service import score_lead


def apply_scoring_result(lead: Lead, scoring_result: dict[str, Any]) -> None:
    """Apply score/classification without changing the lead lifecycle status."""
    lead.score = scoring_result["score"]
    lead.classification = scoring_result["classification"].lower()
    lead.score_reasons = " | ".join(scoring_result["reasons"])


class QualificationService:

    def __init__(self):
        self.agent = LeadQualificationAgent()

    def qualify_and_create_lead(
        self,
        db: Session,
        name: str,
        message: str,
        industry: str,
        phone: str | None = None,
        email: str | None = None,
        source: str | None = None,
        campaign: str | None = None,
        campaign_id: int | None = None,
        attribution_data: dict[str, Any] | None = None,
    ) -> Lead:

        # ---------------------------------------------------------
        # 1. Validate campaign before calling AI
        # ---------------------------------------------------------

        campaign_record = None

        if campaign_id is not None:
            campaign_record = (
                db.query(Campaign)
                .filter(Campaign.id == campaign_id)
                .first()
            )

            if not campaign_record:
                raise ValueError(
                    f"Campaign {campaign_id} not found."
                )

        # ---------------------------------------------------------
        # 2. AI qualification
        # ---------------------------------------------------------

        start_time = time.perf_counter()

        qualification = self.agent.qualify(
            message=message,
            industry=industry,
        )

        processing_time_ms = int(
            (time.perf_counter() - start_time) * 1000
        )

        # ---------------------------------------------------------
        # 3. Determine campaign name
        # ---------------------------------------------------------

        campaign_name = campaign

        if campaign_record is not None:
            campaign_name = campaign_record.name

        # ---------------------------------------------------------
        # 4. Create lead
        # ---------------------------------------------------------

        qualification_data = qualification.qualification_data

        lead = Lead(
            name=name,
            phone=phone,
            email=email,

            industry=qualification.industry,

            campaign_id=campaign_id,
            campaign=campaign_name,

            source=source,
            attribution_data=attribution_data,

            budget=qualification.budget,
            location=qualification.location,
            requirement=qualification.requirement,
            timeline=qualification.timeline,

            qualification_data=qualification_data,
            intent=qualification.intent,

            status="new",
            score=0,
            qualification_confidence=qualification.confidence,
        )

        # ---------------------------------------------------------
        # 5. Score lead
        # ---------------------------------------------------------

        scoring_result = score_lead(lead)

        # Lifecycle status and AI classification are separate concepts.
        # This helper deliberately leaves the initial "new" status unchanged.
        apply_scoring_result(lead, scoring_result)

        # ---------------------------------------------------------
        # 6. Persist lead
        # ---------------------------------------------------------

        db.add(lead)
        db.flush()

        # ---------------------------------------------------------
        # 7. AI execution audit
        # ---------------------------------------------------------

        from app.config.settings import settings

        provider = settings.ai_provider.lower()

        if provider == "groq":
            model = settings.groq_model
        else:
            model = settings.openai_model

        ai_execution = AIExecution(
            lead_id=lead.id,
            provider=settings.ai_provider,
            model=model,
            industry=qualification.industry,
            confidence=qualification.confidence,
            processing_time_ms=processing_time_ms,
            operation="lead_qualification",
        )

        db.add(ai_execution)

        # ---------------------------------------------------------
        # 8. Commit transaction
        # ---------------------------------------------------------

        db.commit()

        db.refresh(lead)

        return lead