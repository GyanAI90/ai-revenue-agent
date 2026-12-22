from types import SimpleNamespace

from app.services.scoring_service import score_lead


lead = SimpleNamespace(
    industry="medical",
    name="Anita Sharma",
    phone="9876543212",
    email="anita@example.com",
    source="Website",
    campaign="Cardiology Appointment Campaign",
    budget=None,
    location="Delhi",
    requirement="Cardiology consultation",
    timeline=None,
    intent=None,
    qualification_data={
        "department": "Cardiology",
        "doctor_preference": "Any cardiologist",
        "appointment_required": True,
        "preferred_date": "Tomorrow",
        "preferred_time": "Morning",
        "patient_type": "Family member",
        "engagement": "high",
    },
)


result = score_lead(lead)

print("\n========== MEDICAL SCORING TEST ==========")
print(f"Score:          {result['score']}/100")
print(f"Classification: {result['classification']}")

print("\nReasons:")

for reason in result["reasons"]:
    print(f"- {reason}")

print("==========================================")