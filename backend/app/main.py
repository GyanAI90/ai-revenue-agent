
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.campaign_metrics import (
    router as campaign_metrics_router,
)
from app.api.campaigns import (
    router as campaigns_router,
)
from app.api.companies import (
    router as companies_router,
)
from app.api.conversions import (
    router as conversions_router,
)
from app.api.leads import (
    router as leads_router,
)
from app.api.qualification import (
    router as qualification_router,
)
from app.api.social_accounts import (
    router as social_accounts_router,
)
from app.api.social_posts import (
    router as social_posts_router,
)

from app.database.connection import (
    Base,
    engine,
)

from app.api.social_engagements import (
    router as social_engagements_router,
)

from app.api.conversations import (
    router as conversations_router,
)

from app.api.messages import (
    router as messages_router,
)

from app.api.agent_workflow import (
    router as agent_workflow_router,
)


# Import all models so SQLAlchemy registers them
# before Base.metadata.create_all().
from app.models import (
    AIExecution,
    Campaign,
    CampaignMetric,
    Company,
    Conversation,
    Conversion,
    FollowUpMessage,
    Lead,
    Message,
    SocialAccount,
    SocialPost,
)


app = FastAPI(
    title="AI Revenue Agent",
    description=(
        "AI-powered lead qualification, campaign "
        "social media and revenue intelligence platform"
    ),
    version="0.1.0",
)


# ---------------------------------------------------------
# CORS CONFIGURATION
# ---------------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------
# DATABASE
# ---------------------------------------------------------

Base.metadata.create_all(bind=engine)


# ---------------------------------------------------------
# API ROUTERS
# ---------------------------------------------------------

app.include_router(companies_router)
app.include_router(campaigns_router)
app.include_router(campaign_metrics_router)
app.include_router(conversions_router)
app.include_router(leads_router)
app.include_router(qualification_router)

app.include_router(social_accounts_router)
app.include_router(social_posts_router)
app.include_router(social_engagements_router)

app.include_router(conversations_router)
app.include_router(messages_router)
app.include_router(agent_workflow_router)


# ---------------------------------------------------------
# ROOT ENDPOINT
# ---------------------------------------------------------

@app.get("/")
def root():
    return {
        "application": "AI Revenue Agent",
        "version": "0.1.0",
        "status": "running",
    }


# ---------------------------------------------------------
# HEALTH CHECK
# ---------------------------------------------------------

@app.get("/health")
def health():
    return {
        "status": "healthy",
    }
