from types import SimpleNamespace

from app.services.scoring_service import score_lead


lead = SimpleNamespace(
    budget="1 Lakh",
    timeline="Within 30 days",
    requirement="3BHK apartment near Golf Course Road",
    source="Facebook",
    location="Gurgaon",
    intent="buy",
)


result = score_lead(lead)

print("\n========== LEAD SCORING TEST ==========")
print(f"Score:          {result['score']}/100")
print(f"Classification: {result['classification']}")
print("\nReasons:")

for reason in result["reasons"]:
    print(f"- {reason}")

print("========================================")