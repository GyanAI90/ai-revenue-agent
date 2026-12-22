from app.database.connection import SessionLocal
from app.services.qualification_service import (
    QualificationService,
)
from app.models.ai_execution import AIExecution

service = QualificationService()

db = SessionLocal()

try:

    result = service.qualify_and_create_lead(
        db=db,
        name="Suresh Kumar",
        phone="9876543210",
        email="suresh@example.com",
        industry="medical",
        source="Website",
        campaign="Cardiology Appointment",
        message="""
        I need an appointment with a cardiologist tomorrow morning.
        I would prefer any available cardiologist.
        This appointment is for my father.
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
    print(
        f"Confidence:    "
        f"{result.qualification_confidence}"
    )

    execution = (
        db.query(AIExecution)
        .filter(AIExecution.lead_id == result.id)
        .first()
    )

    print("\nAI Execution Audit:")

    if execution:
        print(f"- Execution ID:       {execution.id}")
        print(f"- Provider:            {execution.provider}")
        print(f"- Model:               {execution.model}")
        print(f"- Industry:            {execution.industry}")
        print(f"- Confidence:          {execution.confidence}")
        print(
            f"- Processing Time:     "
            f"{execution.processing_time_ms} ms"
        )
        print(f"- Operation:           {execution.operation}")
        print(f"- Created At:          {execution.created_at}")
    else:
        print("- No AI execution record found")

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