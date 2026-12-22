from app.agents.lead_qualification_agent import (
    LeadQualificationAgent,
)


agent = LeadQualificationAgent()


message = """
I need an appointment with a cardiologist tomorrow morning.
I would prefer any available cardiologist.
This appointment is for my father.
"""


result = agent.qualify(
    message=message,
    industry="medical",
)


print("\n========== MEDICAL AI QUALIFICATION TEST ==========")

print(f"Industry:   {result.industry}")
print(f"Budget:     {result.budget}")
print(f"Location:   {result.location}")
print(f"Requirement:{result.requirement}")
print(f"Timeline:   {result.timeline}")
print(f"Intent:     {result.intent}")
print(f"Confidence: {result.confidence}")

print("\nQualification Data:")

for key, value in result.qualification_data.items():
    print(f"- {key}: {value}")

print("===================================================")