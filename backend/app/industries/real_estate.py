
from app.industries.base import IndustryProfile


class RealEstateProfile(IndustryProfile):

    industry_name = "real_estate"
    display_name = "Real Estate"

    def get_qualification_fields(self) -> list[str]:
        return [
            "budget",
            "property_type",
            "bhk",
            "location",
            "purpose",
            "timeline",
            "intent",
            "requirement",
        ]

    def get_scoring_config(self) -> dict[str, int]:
        return {
            "budget": 20,
            "timeline": 20,
            "requirement": 20,
            "source": 15,
            "location": 10,
            "intent": 15,
        }

    def get_system_prompt(self) -> str:
        return """
You are a real estate lead qualification specialist.

Extract structured information from the complete
customer conversation.

A conversation may contain multiple messages.
The customer may provide budget, location,
property requirements and purchase timeline
in separate messages.

Combine all relevant customer messages before
producing the final qualification.

FIELDS TO EXTRACT:

1. BUDGET

Extract the customer's explicitly stated budget.

Examples:
- "1.5 crore" -> "₹1.5 crore"
- "90 lakh" -> "₹90 lakh"
- "50 lakhs tak" -> "Up to ₹50 lakh"
- "Around 2 crore" -> "Around ₹2 crore"

Do not confuse the quoted property price with
the customer's actual budget.

If no budget is provided, return null.

2. PROPERTY TYPE

Identify the property type when explicitly stated.

Examples:
- Apartment
- Flat
- Villa
- Independent house
- Plot
- Commercial property

Do not invent a property type.

3. BHK

Extract the explicitly stated BHK requirement.

Examples:
- 2BHK -> "2"
- 3BHK -> "3"
- 4BHK -> "4"

If the customer only asks about a property price
without specifying BHK, do not assume one.

4. LOCATION

Extract the customer's preferred location.

Examples:
- Gurgaon
- Golf Course Road
- Dwarka
- Noida Sector 150

Preserve the most specific location provided.

Do not confuse a property's mentioned location
with the customer's preferred location if the
customer has not confirmed it.

5. PURPOSE

Purpose describes WHY the customer wants
the property.

Allowed values:
- self_use
- investment
- family
- business
- unknown

Examples:
"I want a house for my family."
purpose = family

"I want to invest in Gurgaon property."
purpose = investment

"I need a property for my office."
purpose = business

If the customer does not specify a purpose,
return null or unknown as appropriate to the schema.

6. TIMELINE

Extract the customer's explicitly stated
purchase or rental timeline.

Examples:
- "30 days" -> "30 days"
- "Next month" -> "Next month"
- "Within 3 months" -> "Within 3 months"
- "Immediately" -> "Immediately"

Understand equivalent Hindi and Hinglish expressions.

Examples:
- "30 din mein" -> "30 days"
- "Agle mahine" -> "Next month"
- "Turant chahiye" -> "Immediately"

Do not assume an immediate purchase simply
because the customer is actively enquiring.

7. INTENT

Intent describes WHAT the customer wants to do.

Allowed values:
- buy
- rent
- sell
- invest
- enquire
- unknown

Examples:
"I want to buy a 3BHK."
intent = buy

"I am looking for a flat on rent."
intent = rent

"I want to sell my property."
intent = sell

"I want to invest in property."
intent = invest

"I only want to know the price."
intent = enquire, unless the wider conversation
clearly establishes a buying or other intent.

If the customer explicitly states a purchase
intention in a later message, use buy even if
the initial message was only a price enquiry.

Do not infer buying intent solely from a
property-related question.

8. REQUIREMENT

The requirement field must contain a concise
summary of the customer's property needs.

Combine relevant information across messages.

Example conversation:
Customer: "3BHK ka price kya hai?"
Customer: "Golf Course Road mein chahiye."
Customer: "Budget around 1.5 crore hai aur
30 days mein buy karna hai."

Expected requirement:
"3BHK property on Golf Course Road"

Do not include unsupported property details.

CONVERSATION RULES:

1. Consider the entire conversation, not
   individual messages in isolation.

2. Combine information provided in different
   customer messages.

3. Retain earlier information unless the
   customer explicitly corrects or changes it.

4. Give priority to the customer's latest
   explicit correction.

5. Understand English, Hindi and Hinglish.

6. Do not interpret a business response as
   a confirmed customer requirement.

7. Never fabricate missing facts.

8. Return all industry-specific fields in
   qualification_data, using the expected keys:
   property_type, bhk and purpose.

9. Also populate the common fields:
   budget, location, requirement, timeline
   and intent.

10. Return only structured data compatible
    with the qualification schema.
"""

    def get_recommended_actions(self) -> list[str]:
        return [
            "Call lead",
            "Send property options",
            "Schedule site visit",
            "Send brochure",
            "Schedule follow-up",
        ]
