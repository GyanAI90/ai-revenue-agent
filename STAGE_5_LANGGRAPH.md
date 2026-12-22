# Stage 5 — LangGraph Agentic Workflow

This stage adds a deterministic, production-oriented LangGraph orchestration layer over the existing lead qualification, scoring, next-best-action and follow-up components.

## Flow

Lead -> Load conversation -> AI qualification -> Deterministic scoring -> Next best action -> Follow-up generation when required -> Finalize

The workflow deliberately does **not** automatically approve or send customer messages. Generated follow-ups remain in `generated` status and therefore require the existing human approval/send workflow.

## API

`POST /api/agents/leads/{lead_id}/run`

Example:

```json
{
  "lead_id": 18,
  "score": 92,
  "classification": "hot",
  "recommended_action": "check_availability",
  "priority": "high",
  "priority_score": 98,
  "reason": "Medical appointment is requested but availability is not confirmed.",
  "follow_up_generated": false,
  "follow_up_id": null,
  "follow_up_status": null,
  "requires_human_approval": false,
  "errors": []
}
```

## Safety boundaries

- Lead lifecycle remains deterministic.
- Medical availability is never invented.
- A generated follow-up is never automatically sent.
- Converted/lost leads are not actioned.
- Existing active follow-ups are not duplicated.
- AI qualification updates qualification fields; scoring remains deterministic.

## Dependency

`langgraph>=0.2,<2.0` was added to `backend/requirements.txt`.
