from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.campaign import Campaign
from app.models.campaign_metric import CampaignMetric
from app.models.conversion import Conversion
from app.models.lead import Lead


def safe_divide(numerator: float, denominator: float) -> float:
    if denominator == 0:
        return 0.0
    return round(numerator / denominator, 2)


class CampaignService:

    # create_metric() and get_metrics() remain unchanged

    @staticmethod
    def get_campaign_analytics(db: Session, campaign_id: int) -> dict:

        campaign = (
            db.query(Campaign)
            .filter(Campaign.id == campaign_id)
            .first()
        )

        if not campaign:
            raise ValueError(
                f"Campaign {campaign_id} not found."
            )

        metric_totals = db.query(
            func.coalesce(
                func.sum(CampaignMetric.impressions), 0
            ).label("impressions"),

            func.coalesce(
                func.sum(CampaignMetric.reach), 0
            ).label("reach"),

            func.coalesce(
                func.sum(CampaignMetric.clicks), 0
            ).label("clicks"),

            func.coalesce(
                func.sum(CampaignMetric.leads), 0
            ).label("leads"),

            func.coalesce(
                func.sum(CampaignMetric.spend), 0
            ).label("spend"),

            func.coalesce(
                func.sum(CampaignMetric.conversions), 0
            ).label("conversions"),

            func.coalesce(
                func.sum(CampaignMetric.conversion_value), 0
            ).label("conversion_value"),

        ).filter(
            CampaignMetric.campaign_id == campaign_id
        ).first()

        impressions = int(metric_totals.impressions or 0)
        reach = int(metric_totals.reach or 0)
        clicks = int(metric_totals.clicks or 0)
        reported_leads = int(metric_totals.leads or 0)
        spend = float(metric_totals.spend or 0)
        reported_conversions = int(
            metric_totals.conversions or 0
        )
        reported_revenue = float(
            metric_totals.conversion_value or 0
        )

        # -------------------------------------------------
        # ATTRIBUTED LEADS
        # -------------------------------------------------

        campaign_leads = (
            db.query(Lead)
            .filter(Lead.campaign_id == campaign_id)
            .all()
        )

        total_leads = len(campaign_leads)

        qualified_leads = sum(
            1
            for lead in campaign_leads
            if lead.score >= 40
        )

        hot_leads = sum(
            1
            for lead in campaign_leads
            if lead.score >= 80
        )

        warm_leads = sum(
            1
            for lead in campaign_leads
            if 60 <= lead.score < 80
        )

        nurture_leads = sum(
            1
            for lead in campaign_leads
            if 40 <= lead.score < 60
        )

        # -------------------------------------------------
        # ACTUAL CONVERSIONS / REVENUE
        # -------------------------------------------------

        completed_conversions = (
            db.query(Conversion)
            .filter(
                Conversion.campaign_id == campaign_id,
                Conversion.status == "completed",
            )
            .all()
        )

        actual_conversions = len(
            completed_conversions
        )

        actual_revenue = sum(
            float(conversion.amount)
            for conversion in completed_conversions
        )

        # -------------------------------------------------
        # CAMPAIGN ANALYTICS
        # -------------------------------------------------

        ctr = safe_divide(
            clicks * 100,
            impressions
        )

        platform_cpl = safe_divide(
            spend,
            reported_leads
        )

        attributed_cpl = safe_divide(
            spend,
            total_leads
        )

        cpql = safe_divide(
            spend,
            qualified_leads
        )

        cost_per_hot_lead = safe_divide(
            spend,
            hot_leads
        )

        actual_conversion_rate = safe_divide(
            actual_conversions * 100,
            total_leads
        )

        actual_revenue_per_lead = safe_divide(
            actual_revenue,
            total_leads
        )

        actual_roas = safe_divide(
            actual_revenue,
            spend
        )

        return {
            "campaign_id": campaign.id,
            "campaign_name": campaign.name,
            "company_id": campaign.company_id,
            "platform": campaign.platform,
            "status": campaign.status,

            "platform_metrics": {
                "impressions": impressions,
                "reach": reach,
                "clicks": clicks,
                "reported_leads": reported_leads,
                "reported_conversions": reported_conversions,
                "spend": round(spend, 2),
                "reported_conversion_value": round(
                    reported_revenue,
                    2
                ),
            },

            "revenue_funnel": {
                "attributed_leads": total_leads,
                "qualified_leads": qualified_leads,
                "hot_leads": hot_leads,
                "warm_leads": warm_leads,
                "nurture_leads": nurture_leads,

                "actual_conversions": actual_conversions,
                "actual_revenue": round(
                    actual_revenue,
                    2
                ),
            },

            "analytics": {
                "ctr": ctr,
                "platform_cpl": platform_cpl,
                "attributed_cpl": attributed_cpl,
                "cpql": cpql,
                "cost_per_hot_lead": cost_per_hot_lead,

                "actual_conversion_rate":
                    actual_conversion_rate,

                "actual_revenue_per_lead":
                    actual_revenue_per_lead,

                "actual_roas":
                    actual_roas,
            },
        }