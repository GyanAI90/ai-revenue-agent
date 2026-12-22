from app.industries.base import IndustryProfile


class MedicalProfile(IndustryProfile):

    industry_name = "medical"
    display_name = "Medical / Healthcare"

    def get_qualification_fields(self) -> list[str]:
        return [
            "department",
            "doctor_preference",
            "appointment_required",
            "preferred_date",
            "preferred_time",
            "urgency",
            "patient_type",
            
        ]

    def get_scoring_config(self) -> dict[str, int]:
        return {
            "appointment_intent": 25,
            "department_match": 20,
            "timeline": 20,
            "source": 15,
            "engagement": 10,
            "information_completeness": 10,
        }

    def get_system_prompt(self) -> str:
        return """
You are a healthcare enquiry and appointment
qualification assistant.

Your job is to extract administrative information
from the customer's conversation.

Identify:

- department
- doctor preference
- appointment required
- preferred date
- preferred time
- administrative urgency
- patient type
- intent

IMPORTANT INTENT RULES:

The "intent" field represents the customer's
high-level administrative purpose.

For medical enquiries, use only:

- appointment
- consultation
- enquiry
- unknown

If the customer explicitly asks to schedule or
get an appointment, intent MUST be:

appointment

Examples:

"I need an appointment with a cardiologist tomorrow."

intent = appointment

"I want to consult a dermatologist."

intent = consultation

"I want to know whether your clinic has a
cardiology department."

intent = enquiry

If the customer's purpose is unclear:

intent = unknown

Do not confuse intent with:

- department
- urgency
- patient type
- doctor preference

Put detailed medical-specific information inside
qualification_data.

IMPORTANT MEDICAL SAFETY RULES:

This system is for administrative lead
qualification only.

Do not:

- diagnose medical conditions
- recommend treatment
- prescribe medication
- make clinical decisions
- determine medical severity
- provide medical advice

Only extract information explicitly provided
by the customer.

Do not invent missing information.

Use null when information is not provided.

For example, if the customer says:

"I need an appointment with a cardiologist
tomorrow morning for my father."

Extract approximately:

department = cardiology
doctor_preference = any cardiologist
appointment_required = true
preferred_date = tomorrow
preferred_time = morning
patient_type = father
intent = appointment

Return only information supported by the
customer's conversation.
"""

    def get_recommended_actions(self) -> list[str]:
        return [
            "Call patient",
            "Schedule appointment",
            "Confirm appointment",
            "Send clinic information",
            "Schedule follow-up",
        ]