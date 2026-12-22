from app.database.connection import SessionLocal
from app.services.qualification_service import (
    QualificationService,
)


service = QualificationService()

db = SessionLocal()

try:

    result = service.qualify_and_create_lead(
        db=db,
        name="Rajesh Kumar",
        phone="9876543210",
        email="rajesh@example.com",
        industry="real_estate",
        source="Facebook",
        campaign="Gurgaon 3BHK Campaign",
        message="""
        I want to buy a 3BHK apartment in Gurgaon.
        My budget is around 1.5 crore.
        I want to purchase within 30 days.
        It is for my own family.
        """,
    )

    print("\n========== QUALIFICATION SERVICE TEST ==========")

    print(f"Lead ID:       {result.id}")
    print(f"Name:          {result.name}")
    print(f"Industry:      {result.industry}")
    print(f"Budget:        {result.budget}")
    print(f"Location:      {result.location}")
    print(f"Requirement:   {result.requirement}")
    print(f"Timeline:      {result.timeline}")
    print(f"Intent:        {result.intent}")

    print("\nQualification Data:")

    for key, value in (
        result.qualification_data or {}
    ).items():
        print(f"- {key}: {value}")

    print("\nScoring:")
    print(f"Score:         {result.score}/100")
    print(f"Status:        {result.status.upper()}")

    print("\nScore Reasons:")

    if result.score_reasons:
        for reason in result.score_reasons.split(" | "):
            print(f"- {reason}")

    print("================================================")

finally:
    db.close()