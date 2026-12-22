from app.industries.base import IndustryProfile
from app.industries.medical import MedicalProfile
from app.industries.real_estate import RealEstateProfile


INDUSTRY_PROFILES: dict[str, IndustryProfile] = {
    "real_estate": RealEstateProfile(),
    "medical": MedicalProfile(),
}


def get_industry_profile(industry: str) -> IndustryProfile:
    """
    Return the configured profile for an industry.
    """

    normalized_industry = industry.strip().lower()

    profile = INDUSTRY_PROFILES.get(normalized_industry)

    if profile is None:
        supported = ", ".join(
            sorted(INDUSTRY_PROFILES.keys())
        )

        raise ValueError(
            f"Unsupported industry '{industry}'. "
            f"Supported industries: {supported}"
        )

    return profile


def get_supported_industries() -> list[str]:
    """Return all currently registered industries."""

    return sorted(INDUSTRY_PROFILES.keys())