from app.agents.lead_qualification_agent import (
    LeadQualificationAgent,
)


agent = LeadQualificationAgent()


message = """
Hi, I am looking for a 3BHK apartment in Gurgaon.
My budget is around 1.5 crore and I want to buy
within the next 30 days. This is for my own family.
"""


result = agent.qualify(
    message=message,
    industry="real_estate",
)


print("\n========== AI QUALIFICATION TEST ==========")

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

print("==========================================")