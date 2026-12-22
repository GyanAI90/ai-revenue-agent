from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.agentic.lead_workflow import LeadAgentWorkflow
from app.database.connection import get_db
from app.models.lead import Lead
from app.schemas.agent_workflow import AgentWorkflowResponse


router = APIRouter(
    prefix="/api/agents/leads",
    tags=["Agentic Workflow"],
)


@router.post(
    "/{lead_id}/run",
    response_model=AgentWorkflowResponse,
)
def run_lead_workflow(
    lead_id: int,
    db: Session = Depends(get_db),
):
    if not db.query(Lead).filter(Lead.id == lead_id).first():
        raise HTTPException(status_code=404, detail="Lead not found.")

    workflow = LeadAgentWorkflow(db)
    result = workflow.run(lead_id)

    errors = result.get("errors", [])
    if errors and not result.get("lead"):
        raise HTTPException(status_code=400, detail=errors)

    decision = result.get("next_best_action", {})
    action = decision.get("recommended_action")
    action_value = getattr(action, "value", action)
    follow_up = result.get("follow_up") or {}

    return AgentWorkflowResponse(
        lead_id=lead_id,
        score=result.get("score"),
        classification=result.get("classification"),
        recommended_action=action_value,
        priority=decision.get("priority"),
        priority_score=decision.get("priority_score"),
        reason=decision.get("reason"),
        action_status=result.get("action_status"),
        follow_up_generated=bool(follow_up.get("id")),
        follow_up_id=follow_up.get("id"),
        follow_up_status=follow_up.get("status"),
        requires_human_approval=bool(follow_up.get("id")) and follow_up.get("status") == "generated",
        errors=errors,
    )
