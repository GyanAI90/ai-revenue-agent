# Stage 6 — Workflow Reliability and Routing

## Included changes

1. Fixed the malformed `requests` dependency line in `backend/requirements.txt`.
2. Corrected new-lead creation so lifecycle `status` remains `new` and AI `classification` is stored separately.
3. Added non-destructive qualification merging. Null/blank AI extraction values no longer erase existing lead fields or qualification metadata.
4. Added explicit LangGraph conditional paths for `qualify`, `follow_up`, `call`, `check_availability`, `wait_for_reply`, `mark_lost`, and `no_action`.
5. `mark_lost` is a recommendation requiring human review; the workflow does not silently change lifecycle status.
6. Added `action_status` to the workflow response so callers can distinguish completed qualification, human action required, waiting, and generated follow-up awaiting approval.
7. Improved error boundaries: AI-provider failures are reported as workflow errors; database flush/commit failures are not misreported as AI failures. Valid partial work is committed when a non-fatal AI operation fails.
8. Added focused tests for qualification preservation, all conditional routes, and graph compilation.

## No database migration

These changes do not add or alter database columns.

## Local verification

From the project root, activate the existing virtual environment and run:

```powershell
.\venv\Scripts\activate
cd backend
python -m pip install -r requirements.txt
$env:DATABASE_URL = "postgresql+psycopg2://revenue_user:YOUR_PASSWORD@localhost:5432/revenue_agent"
python -m pytest tests/test_stage6_workflow.py -q
python -m compileall -q app tests
```

Use the actual database password from your local `.env`; do not share it. The ZIP has been syntax-checked in the build environment. Full PostgreSQL/API integration must be verified against the user's local database because its credentials and data are not included in the archive.

## API behavior

`POST /api/agents/leads/{lead_id}/run` retains its existing response fields and adds `action_status`.
