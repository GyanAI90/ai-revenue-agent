import re

from app.ai import get_ai_provider
from app.industries import get_industry_profile
from app.schemas.qualification import LeadQualification


class LeadQualificationAgent:
    """
    Industry-aware AI lead qualification agent.

    Uses the configured AI provider for semantic extraction
    and deterministic enrichment for explicit high-confidence
    facts found in the conversation.

    The agent does not calculate the final lead score.
    """

    def __init__(self) -> None:
        self.provider = get_ai_provider()

    def qualify(
        self,
        message: str,
        industry: str,
    ) -> LeadQualification:

        # -----------------------------------------------------
        # 1. Get industry profile
        # -----------------------------------------------------

        profile = get_industry_profile(industry)

        qualification_fields = (
            profile.get_qualification_fields()
        )

        industry_prompt = (
            profile.get_system_prompt()
        )

        # -----------------------------------------------------
        # 2. System prompt
        # -----------------------------------------------------

        system_prompt = f"""
You are an expert AI lead qualification assistant
for the {profile.display_name} industry.

Your task is to extract accurate structured information
from the complete customer conversation.

INDUSTRY:
{profile.industry_name}

FIELDS TO EXTRACT:
{qualification_fields}

INDUSTRY-SPECIFIC INSTRUCTIONS:
{industry_prompt}

CONVERSATION RULES:

1. Treat the entire input as one continuous conversation.

2. Combine information provided across different
   customer messages.

3. Do not evaluate messages independently.

4. Preserve explicit information from earlier messages
   unless the customer later corrects it.

5. Understand English, Hindi, Hinglish and common
   conversational expressions.

6. Extract explicit values even when they are expressed
   informally.

7. Never invent information.

8. Use null when a field is genuinely absent.

9. The industry must remain:
   {profile.industry_name}

10. Confidence must reflect the quality of the
    information actually present.

11. Return structured data only.
"""

        # -----------------------------------------------------
        # 3. User prompt
        # -----------------------------------------------------

        user_prompt = f"""
Analyze the complete customer conversation below.

IMPORTANT:
- Combine all customer messages.
- Do not ignore information from earlier messages.
- Extract explicit budget, location, requirement,
  timeline and intent.
- Understand Hindi and Hinglish.
- Do not invent missing information.

CUSTOMER CONVERSATION:

{message}

Return the final consolidated qualification.
"""

        # -----------------------------------------------------
        # 4. AI extraction
        # -----------------------------------------------------

        result = self.provider.generate_structured(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_schema=LeadQualification,
        )

        # -----------------------------------------------------
        # 5. Validate industry
        # -----------------------------------------------------

        if result.industry != profile.industry_name:
            raise ValueError(
                "AI returned an unexpected industry: "
                f"{result.industry}"
            )

        # -----------------------------------------------------
        # 6. Deterministic enrichment
        #
        # Only fills fields when explicit evidence exists.
        # Existing AI values are preserved.
        # -----------------------------------------------------

        result = self._enrich_explicit_facts(
            result=result,
            message=message,
            industry=industry,
        )

        return result

    @staticmethod
    def _enrich_explicit_facts(
        result: LeadQualification,
        message: str,
        industry: str,
    ) -> LeadQualification:

        if not message:
            return result

        normalized = " ".join(
            message.strip().split()
        )

        lower_text = normalized.lower()

        # -----------------------------------------------------
        # Real Estate enrichment
        # -----------------------------------------------------

        if industry == "real_estate":

            # -------------------------------------------------
            # BHK
            # -------------------------------------------------

            if not result.qualification_data.get("bhk"):
                bhk_match = re.search(
                    r"\b([1-6])\s*bhk\b",
                    lower_text,
                    re.IGNORECASE,
                )

                if bhk_match:
                    result.qualification_data["bhk"] = (
                        bhk_match.group(1)
                    )

            # -------------------------------------------------
            # Budget
            # -------------------------------------------------

            if not result.budget:

                crore_match = re.search(
                    r"""
                    (?:
                        budget
                        |
                        around
                        |
                        approx(?:imately)?
                        |
                        roughly
                        |
                        upto
                        |
                        up\s*to
                    )?
                    \s*
                    ₹?\s*
                    (\d+(?:\.\d+)?)
                    \s*
                    crore
                    """,
                    lower_text,
                    re.IGNORECASE | re.VERBOSE,
                )

                lakh_match = re.search(
                    r"""
                    (?:
                        budget
                        |
                        around
                        |
                        approx(?:imately)?
                        |
                        roughly
                        |
                        upto
                        |
                        up\s*to
                    )?
                    \s*
                    ₹?\s*
                    (\d+(?:\.\d+)?)
                    \s*
                    lakhs?
                    """,
                    lower_text,
                    re.IGNORECASE | re.VERBOSE,
                )

                if crore_match:
                    value = crore_match.group(1)
                    result.budget = f"₹{value} crore"

                elif lakh_match:
                    value = lakh_match.group(1)
                    result.budget = f"₹{value} lakh"

            # -------------------------------------------------
            # Location
            # -------------------------------------------------

            if not result.location:

                location_patterns = [
                    r"(?:in|at|near|on)\s+"
                    r"([A-Za-z][A-Za-z\s-]{2,60}?)"
                    r"(?:\s+(?:mein|me|chahiye|property|flat|"
                    r"apartment|hai|for|with)\b|[.,!?]|$)",

                    r"([A-Za-z][A-Za-z\s-]{2,60}?)"
                    r"\s+mein\s+chahiye",
                ]

                for pattern in location_patterns:
                    location_match = re.search(
                        pattern,
                        normalized,
                        re.IGNORECASE,
                    )

                    if location_match:
                        candidate = (
                            location_match.group(1)
                            .strip()
                        )

                        candidate_lower = candidate.lower()

                        # Avoid extracting generic words as locations.
                        excluded = {
                            "budget",
                            "property",
                            "flat",
                            "apartment",
                            "house",
                            "home",
                            "bhk",
                            "price",
                            "location",
                        }

                        if candidate_lower not in excluded:
                            result.location = candidate
                            break

            # -------------------------------------------------
            # Timeline
            # -------------------------------------------------

            if not result.timeline:

                timeline_patterns = [
                    r"(\d+)\s*(?:days?|din)\s*"
                    r"(?:mein|me|within)?",

                    r"(?:within|in)\s+"
                    r"(\d+)\s*(?:days?|din)",

                    r"(\d+)\s*(?:weeks?|haft(?:e|on)?)",

                    r"(\d+)\s*(?:months?|mahine?)",
                ]

                for pattern in timeline_patterns:

                    timeline_match = re.search(
                        pattern,
                        lower_text,
                        re.IGNORECASE,
                    )

                    if timeline_match:

                        value = timeline_match.group(1)

                        if (
                            "week" in timeline_match.group(0)
                            or "haft" in timeline_match.group(0)
                        ):
                            result.timeline = (
                                f"{value} weeks"
                            )

                        elif (
                            "month"
                            in timeline_match.group(0)
                            or "mah"
                            in timeline_match.group(0)
                        ):
                            result.timeline = (
                                f"{value} months"
                            )

                        else:
                            result.timeline = (
                                f"{value} days"
                            )

                        break

            # -------------------------------------------------
            # Intent
            # -------------------------------------------------

            if not result.intent or (
                result.intent.lower() == "enquire"
            ):

                purchase_patterns = [
                    r"\bbuy\b",
                    r"\bpurchase\b",
                    r"\bbuying\b",
                    r"\bkharid\b",
                    r"\bkharidna\b",
                    r"\bkharidunga\b",
                    r"\bkharidna\s+hai\b",
                ]

                for pattern in purchase_patterns:
                    if re.search(
                        pattern,
                        lower_text,
                        re.IGNORECASE,
                    ):
                        result.intent = "buy"
                        break

        return result