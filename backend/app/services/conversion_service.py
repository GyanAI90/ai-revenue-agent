from sqlalchemy.orm import Session

from app.models.campaign import Campaign
from app.models.conversion import Conversion
from app.models.lead import Lead


class ConversionService:

    @staticmethod
    def create_conversion(
        db: Session,
        conversion_data,
    ) -> Conversion:

        lead = (
            db.query(Lead)
            .filter(
                Lead.id == conversion_data.lead_id
            )
            .first()
        )

        if not lead:
            raise ValueError(
                f"Lead {conversion_data.lead_id} not found."
            )

        campaign_id = conversion_data.campaign_id

        # If campaign_id isn't explicitly supplied,
        # automatically inherit the lead's campaign.
        if campaign_id is None:
            campaign_id = lead.campaign_id

        if campaign_id is not None:

            campaign = (
                db.query(Campaign)
                .filter(
                    Campaign.id == campaign_id
                )
                .first()
            )

            if not campaign:
                raise ValueError(
                    f"Campaign {campaign_id} not found."
                )

        conversion = Conversion(
            lead_id=lead.id,
            campaign_id=campaign_id,
            conversion_type=(
                conversion_data.conversion_type
            ),
            status=conversion_data.status,
            conversion_date=(
                conversion_data.conversion_date
            ),
            amount=conversion_data.amount,
            currency=conversion_data.currency,
            product_service=(
                conversion_data.product_service
            ),
            notes=conversion_data.notes,
        )

        db.add(conversion)

        # Update lead status when a completed conversion
        # is recorded.
        if conversion_data.status.lower() == "completed":
            lead.status = "converted"

        db.commit()
        db.refresh(conversion)

        return conversion

    @staticmethod
    def get_campaign_conversions(
        db: Session,
        campaign_id: int,
    ) -> list[Conversion]:

        campaign = (
            db.query(Campaign)
            .filter(
                Campaign.id == campaign_id
            )
            .first()
        )

        if not campaign:
            raise ValueError(
                f"Campaign {campaign_id} not found."
            )

        return (
            db.query(Conversion)
            .filter(
                Conversion.campaign_id == campaign_id
            )
            .order_by(
                Conversion.conversion_date.desc()
            )
            .all()
        )

    @staticmethod
    def get_campaign_revenue(
        db: Session,
        campaign_id: int,
    ) -> dict:

        campaign = (
            db.query(Campaign)
            .filter(
                Campaign.id == campaign_id
            )
            .first()
        )

        if not campaign:
            raise ValueError(
                f"Campaign {campaign_id} not found."
            )

        conversions = (
            db.query(Conversion)
            .filter(
                Conversion.campaign_id == campaign_id,
                Conversion.status == "completed",
            )
            .all()
        )

        total_conversions = len(conversions)

        total_revenue = sum(
            float(conversion.amount)
            for conversion in conversions
        )

        return {
            "campaign_id": campaign.id,
            "campaign_name": campaign.name,
            "completed_conversions": total_conversions,
            "actual_revenue": round(
                total_revenue,
                2,
            ),
            "currency": "INR",
        }