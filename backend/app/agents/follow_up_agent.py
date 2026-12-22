from app.ai.factory import get_ai_provider
from app.schemas.lead import FollowUpMessage


class FollowUpAgent:
    def __init__(self):
        self.provider = get_ai_provider()

    def generate(
        self,
        lead,
        conversation_context: str = "",
    ) -> FollowUpMessage:

        system_prompt = """
You are an AI sales follow-up assistant.

Generate a concise, natural and useful follow-up message
based only on the information provided.

Rules:
- Do not invent customer information.
- Do not invent products, prices, appointments,
  availability or commitments.
- A requested appointment is NOT the same as a confirmed appointment.
- Never state or imply that an appointment has been booked
  or confirmed unless the supplied information explicitly
  confirms that it was booked.
- Never invent doctor availability, appointment times,
  booking IDs, prices or confirmations.
- Respect the lead's industry.
- Use the customer's language when clear from the conversation.
- Keep the message professional and conversational.
- Do not mention internal AI scoring or classification.
- Include a clear but non-pushy call to action.
- For medical leads, do not provide medical diagnosis
  or treatment advice.
- Base the follow-up primarily on the conversation history.
- Do not repeat questions that the customer has already answered.
- Return only the requested structured output.
- For medical appointment follow-ups, never imply that a doctor,
  appointment slot, or service is available unless availability
  is explicitly confirmed in the supplied conversation.
- Prefer "we can help coordinate", "we can check availability",
  or similar wording when availability is not confirmed.
  For medical appointments:
- Never imply that a doctor or appointment slot is available unless
  availability is explicitly confirmed in the conversation.
- Never claim that an appointment is booked or confirmed unless this
  is explicitly confirmed.
- When availability is unknown, say that availability can be checked.
"""

        user_prompt = f"""
Lead information:

Name: {lead.name}
Industry: {lead.industry}
Classification: {lead.classification}
Score: {lead.score}
Status: {lead.status}
Source: {lead.source}
Budget: {lead.budget}
Location: {lead.location}
Requirement: {lead.requirement}
Timeline: {lead.timeline}
Intent: {lead.intent}

Qualification data:
{lead.qualification_data}

Conversation history:
{conversation_context}

Generate the most appropriate follow-up message based on
the lead information and the complete conversation history.
"""

        return self.provider.generate_structured(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_schema=FollowUpMessage,
        )