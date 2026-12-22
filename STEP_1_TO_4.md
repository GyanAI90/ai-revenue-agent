# AI Revenue Agent — Steps 1 to 4

This package completes the backend foundation through Step 4.

## Step 1 — Stabilize current follow-up lifecycle

Supported lifecycle:

`generated -> approved -> sent -> replied -> converted`

Cancellation is supported from `generated` and `approved`.

The `/send` endpoint is a simulation only. It changes the persisted status and
sets `sent_at`; it does not send an external email/WhatsApp/SMS message.

The `/reply` endpoint persists the inbound customer message and moves the
follow-up to `replied`.

## Step 2 — Lead Work Queue

Endpoint:

`GET /api/leads/work-queue`

Optional query parameters:

- `industry`
- `classification`
- `limit`

The response prioritizes active leads and provides an explainable recommended
action, priority, and reason.

## Step 3 — Qualification-aware actioning

The work queue checks current lead data and conversation/follow-up state before
recommending the next action. It recognizes incomplete qualification and recent
customer replies.

## Step 4 — Next Best Action

Endpoint:

`GET /api/leads/{lead_id}/next-best-action`

Supported actions:

- `no_action`
- `qualify`
- `follow_up`
- `call`
- `check_availability`
- `wait_for_reply`
- `mark_lost`

The Step 1-4 decision layer is deliberately deterministic and explainable.
It does not use an LLM and does not execute external actions automatically.

Stage 5 will introduce the LangGraph agent workflow around this foundation.

## Required database migration

The follow-up table needs `sent_at` if it does not already exist:

```sql
ALTER TABLE follow_up_messages
ADD COLUMN IF NOT EXISTS sent_at TIMESTAMP NULL;
```

## Smoke test

From the `backend` directory:

```powershell
python test_work_queue.py
```

For API testing, start FastAPI normally and call:

```text
GET /api/leads/work-queue
GET /api/leads/18/next-best-action
```

No API key is required for the deterministic Step 2-4 decision layer.
