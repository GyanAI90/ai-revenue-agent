
import time

from sqlalchemy.orm import Session

from app.agents.lead_qualification_agent import LeadQualificationAgent
from app.config.settings import settings
from app.models.ai_execution import AIExecution
from app.models.conversation import Conversation
from app.models.lead import Lead
from app.models.message import Message
from app.services.scoring_service import score_lead


class ConversationQualificationService:

    @staticmethod
    def qualify_conversation(
        db: Session,
        conversation_id: int,
    ):
        try:
            # 1. Lock and retrieve the conversation.
            # This helps prevent concurrent duplicate qualification.
            conversation = (
                db.query(Conversation)
                .filter(Conversation.id == conversation_id)
                .with_for_update()
                .first()
            )

            if not conversation:
                raise ValueError(
                    f"Conversation {conversation_id} not found."
                )

            # 2. Retrieve the complete conversation history.
            messages = (
                db.query(Message)
                .filter(
                    Message.conversation_id == conversation_id
                )
                .order_by(
                    Message.created_at.asc(),
                    Message.id.asc(),
                )
                .all()
            )

            if not messages:
                raise ValueError(
                    "Conversation does not contain any messages."
                )

            # 3. Build the complete conversation context.
            conversation_text = []

            for message in messages:
                direction = (
                    (message.direction or "").lower()
                )

                speaker = (
                    "Customer"
                    if direction in ("inbound", "customer")
                    else "Business"
                )

                if message.content and message.content.strip():
                    conversation_text.append(
                        f"{speaker}: {message.content.strip()}"
                    )

            combined_message = "\n".join(conversation_text)

            if not combined_message.strip():
                raise ValueError(
                    "Conversation does not contain usable message content."
                )

            # 4. Determine the industry.
            # Use the existing lead's industry when available.
            # Otherwise, retain the current real_estate default.
            #industry = "real_estate"
            industry = conversation.industry

            lead = None

            if conversation.lead_id is not None:
                lead = (
                    db.query(Lead)
                    .filter(Lead.id == conversation.lead_id)
                    .with_for_update()
                    .first()
                )

            # 5. Prepare source and attribution.
            source = (
                conversation.provider.lower()
                if conversation.provider
                else None
            )

            attribution_data = {
                "provider": conversation.provider,
                "external_conversation_id": (
                    conversation.external_conversation_id
                ),
                "social_account_id": (
                    conversation.social_account_id
                ),
                "social_post_id": conversation.social_post_id,
                "campaign_id": conversation.campaign_id,
                "customer_external_id": (
                    conversation.customer_external_id
                ),
                "entry_point": "social_conversation",
            }

            # 6. Qualify the complete conversation.
            start_time = time.perf_counter()

            agent = LeadQualificationAgent()
            qualification = agent.qualify(
                message=combined_message,
                industry=industry,
            )

            processing_time_ms = int(
                (time.perf_counter() - start_time) * 1000
            )

            # 7. Create a new lead or update the existing one.
            is_new_lead = lead is None

            if is_new_lead:
                lead = Lead(
                    name=(
                        conversation.customer_name
                        or "Unknown Customer"
                    ),
                    phone=conversation.customer_phone,
                    email=None,
                    industry=qualification.industry,
                    campaign_id=conversation.campaign_id,
                    source=source,
                    attribution_data=attribution_data,
                )
                db.add(lead)
            else:
                # Refresh the qualification from the full history.
                # Preserve contact information already collected.
                if conversation.customer_name:
                    lead.name = conversation.customer_name

                if conversation.customer_phone:
                    lead.phone = conversation.customer_phone

                lead.industry = qualification.industry
                lead.campaign_id = conversation.campaign_id
                lead.source = source
                lead.attribution_data = attribution_data

            # 8. Update qualification fields.
            lead.budget = qualification.budget
            lead.location = qualification.location
            lead.requirement = qualification.requirement
            lead.timeline = qualification.timeline
            lead.qualification_data = (
                qualification.qualification_data
            )
            lead.intent = qualification.intent
            lead.qualification_confidence = (
                qualification.confidence
            )

            # 9. Recalculate the lead score.
            scoring_result = score_lead(lead)

            lead.score = scoring_result["score"]
            lead.score_reasons = " | ".join(
                scoring_result["reasons"]
            )

            # Store AI qualification separately from sales lifecycle.
            lead.classification = (
                scoring_result["classification"].lower()
            )

            # New leads start in the sales lifecycle as "new".
            # Existing lifecycle statuses must not be overwritten
            # by AI qualification.
            if not lead.status or lead.status.lower() in {
                "hot",
                "warm",
                "nurture",
                "low",
            }:
                lead.status = "new"          
            
            # 10. Flush to obtain the lead ID before audit logging.
            db.flush()

            # 11. Link the conversation to the lead.
            conversation.lead_id = lead.id

            # 12. Record AI execution details.
            model = (
                settings.groq_model
                if settings.ai_provider.lower() == "groq"
                else settings.openai_model
            )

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

            # 13. Commit the lead, conversation link and audit log
            # together in one transaction.
            db.commit()
            db.refresh(lead)
            db.refresh(conversation)

            return lead

        except Exception:
            db.rollback()
            raise