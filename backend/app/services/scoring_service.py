from typing import Any

from app.industries import get_industry_profile


def classify_score(score: int) -> str:
    """
    Convert a numeric score into a business priority.
    """

    if score >= 80:
        return "HOT"

    if score >= 60:
        return "WARM"

    if score >= 40:
        return "NURTURE"

    return "LOW"


def score_real_estate_lead(lead: Any) -> dict:
    """
    Real Estate scoring logic.

    Maximum score: 100
    """

    score = 0
    reasons = []

    # ---------------------------------------------------------
    # Budget — 20 points
    # ---------------------------------------------------------

    budget = (lead.budget or "").lower()

    if any(value in budget for value in ["crore", "cr"]):
        score += 20
        reasons.append("Strong budget signal")

    elif any(value in budget for value in ["lakh", "lac"]):
        score += 15
        reasons.append("Good budget signal")

    elif budget:
        score += 10
        reasons.append("Budget information provided")

    else:
        reasons.append("Budget not provided")

    # ---------------------------------------------------------
    # Timeline — 20 points
    # ---------------------------------------------------------

    timeline = (lead.timeline or "").lower()

    if any(
        value in timeline
        for value in [
            "today",
            "immediately",
            "urgent",
            "within 7 days",
            "7 days",
        ]
    ):
        score += 20
        reasons.append("Very short purchase timeline")

    elif any(
        value in timeline
        for value in [
            "30 days",
            "1 month",
            "within month",
        ]
    ):
        score += 18
        reasons.append("Strong purchase timeline")

    elif any(
        value in timeline
        for value in [
            "3 month",
            "3 months",
            "90 days",
        ]
    ):
        score += 12
        reasons.append("Moderate purchase timeline")

    elif timeline:
        score += 8
        reasons.append("Timeline provided")

    else:
        reasons.append("Purchase timeline not provided")

    # ---------------------------------------------------------
    # Requirement — 20 points
    # ---------------------------------------------------------

    requirement = (lead.requirement or "").strip()

    if requirement:
        score += 20
        reasons.append("Clear property requirement")

    else:
        reasons.append("Property requirement not provided")

    # ---------------------------------------------------------
    # Source — 15 points
    # ---------------------------------------------------------

    source = (lead.source or "").lower()

    if source in [
        "website",
        "whatsapp",
        "phone",
        "referral",
    ]:
        score += 15
        reasons.append("High-intent lead source")

    elif source in [
        "facebook",
        "instagram",
        "google",
    ]:
        score += 12
        reasons.append("Digital marketing lead source")

    elif source:
        score += 8
        reasons.append("Lead source available")

    else:
        reasons.append("Lead source not provided")

    # ---------------------------------------------------------
    # Location — 10 points
    # ---------------------------------------------------------

    location = (lead.location or "").strip()

    if location:
        score += 10
        reasons.append("Location requirement identified")

    else:
        reasons.append("Location not provided")

    # ---------------------------------------------------------
    # Intent — 15 points
    # ---------------------------------------------------------

    intent = (lead.intent or "").lower()

    if intent in ["buy", "purchase"]:
        score += 15
        reasons.append("Strong buying intent")

    elif intent in ["interested", "medium"]:
        score += 10
        reasons.append("Moderate buying intent")

    elif intent:
        score += 5
        reasons.append("Intent information available")

    else:
        reasons.append("Buying intent not yet identified")

    return {
        "score": min(score, 100),
        "classification": classify_score(score),
        "reasons": reasons,
    }


def score_medical_lead(lead: Any) -> dict:
    """
    Medical / Healthcare enquiry scoring.

    This is administrative prioritization only.
    It does NOT make clinical decisions.

    Maximum score: 100
    """

    score = 0
    reasons = []

    qualification_data = lead.qualification_data or {}

    # ---------------------------------------------------------
    # Appointment intent — 25 points
    # ---------------------------------------------------------

    intent = (lead.intent or "").lower()

    appointment_required = qualification_data.get(
        "appointment_required"
    )

    if intent == "appointment" or appointment_required is True:
        score += 25
        reasons.append("Appointment explicitly requested")

    elif appointment_required is False:
        reasons.append("Appointment not currently required")

    else:
        reasons.append(
            "Appointment requirement not identified"
        )

    # ---------------------------------------------------------
    # Department — 20 points
    # ---------------------------------------------------------

    department = qualification_data.get("department")

    if department:
        score += 20
        reasons.append("Medical department identified")

    else:
        reasons.append(
            "Medical department not identified"
        )

    # ---------------------------------------------------------
    # Timeline — 20 points
    # ---------------------------------------------------------

    timeline = (
        qualification_data.get("preferred_date")
        or lead.timeline
        or ""
    ).lower()

    if any(
        value in timeline
        for value in [
            "today",
            "immediately",
            "urgent",
        ]
    ):
        score += 20
        reasons.append("Immediate appointment preference")

    elif any(
        value in timeline
        for value in [
            "tomorrow",
            "this week",
            "next week",
        ]
    ):
        score += 20
        reasons.append("Near-term appointment preference")

    elif timeline:
        score += 10
        reasons.append("Appointment timeline provided")

    else:
        reasons.append(
            "Appointment timeline not provided"
        )

    # ---------------------------------------------------------
    # Source — 15 points
    # ---------------------------------------------------------

    source = (lead.source or "").lower()

    if source in [
        "website",
        "whatsapp",
        "phone",
        "referral",
    ]:
        score += 15
        reasons.append("High-intent enquiry source")

    elif source in [
        "facebook",
        "instagram",
        "google",
    ]:
        score += 12
        reasons.append("Digital enquiry source")

    elif source:
        score += 8
        reasons.append("Enquiry source available")

    else:
        reasons.append(
            "Enquiry source not provided"
        )

    # ---------------------------------------------------------
    # Engagement — 10 points
    # ---------------------------------------------------------

    engagement = qualification_data.get("engagement")

    if engagement in [
        "high",
        "active",
        "responsive",
    ]:
        score += 10
        reasons.append("High engagement")

    elif engagement:
        score += 5
        reasons.append(
            "Engagement information available"
        )

    else:
        reasons.append(
            "Engagement information not available"
        )

    # ---------------------------------------------------------
    # Information completeness — 10 points
    # ---------------------------------------------------------

    important_fields = [
        qualification_data.get("department"),
        qualification_data.get("preferred_date"),
        qualification_data.get("preferred_time"),
        qualification_data.get("patient_type"),
    ]

    provided_fields = sum(
        1
        for field in important_fields
        if field
    )

    if provided_fields >= 3:
        score += 10
        reasons.append(
            "Complete administrative information"
        )

    elif provided_fields >= 1:
        score += 5
        reasons.append(
            "Some administrative information provided"
        )

    else:
        reasons.append(
            "Administrative information incomplete"
        )

    return {
        "score": min(score, 100),
        "classification": classify_score(score),
        "reasons": reasons,
    }


def score_lead(lead: Any) -> dict:
    """
    Main industry-aware scoring entry point.
    """

    industry = (
        getattr(
            lead,
            "industry",
            "real_estate",
        )
        or "real_estate"
    ).lower()

    # Validate that the industry exists.
    get_industry_profile(industry)

    if industry == "real_estate":
        return score_real_estate_lead(lead)

    if industry == "medical":
        return score_medical_lead(lead)

    raise ValueError(
        f"Scoring is not implemented for industry: {industry}"
    )