"""Basic smoke tests for the deterministic work-queue/NBA decision layer."""

from types import SimpleNamespace

from app.services.next_best_action_service import build_next_best_action


def lead(**overrides):
    values = dict(
        id=1,
        name="Test Lead",
        industry="real_estate",
        classification="hot",
        score=90,
        status="new",
        phone="9999999999",
        requirement="3 BHK",
        location="Gurgaon",
        budget="1 crore",
        timeline="30 days",
        qualification_data={},
    )
    values.update(overrides)
    return SimpleNamespace(**values)


def follow_up(status):
    return SimpleNamespace(
        status=status,
        created_at=None,
        sent_at=None,
    )


def test_generated_follow_up():
    result = build_next_best_action(lead(), follow_up("generated"), None)
    assert result["recommended_action"].value == "follow_up"


def test_sent_follow_up_waits():
    result = build_next_best_action(lead(), follow_up("sent"), None)
    assert result["recommended_action"].value == "wait_for_reply"


def test_replied_follow_up_qualifies():
    result = build_next_best_action(lead(), follow_up("replied"), None)
    assert result["recommended_action"].value == "qualify"


def test_medical_appointment_checks_availability():
    result = build_next_best_action(
        lead(
            industry="medical",
            qualification_data={
                "appointment_required": True,
                "department": "cardiology",
            },
        ),
        None,
        None,
    )
    assert result["recommended_action"].value == "check_availability"


def test_converted_lead_has_no_action():
    result = build_next_best_action(lead(status="converted"), None, None)
    assert result["recommended_action"].value == "no_action"


if __name__ == "__main__":
    test_generated_follow_up()
    test_sent_follow_up_waits()
    test_replied_follow_up_qualifies()
    test_medical_appointment_checks_availability()
    test_converted_lead_has_no_action()
    print("Work queue / Next Best Action smoke tests passed.")
