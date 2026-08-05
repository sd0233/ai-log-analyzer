from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import events, query, incidents, ingest, resolution, auth
from app.config import settings
from app.database import Base, engine
from app.routers import events, query, incidents
from app.issue_rules import ISSUE_TYPE_LABELS
from app.routers import events, query, incidents, ingest
from app.routers import events, query, incidents, ingest, resolution

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Log Analyser",
    description="Normalizes logs from Splunk, Geneos and New Relic, answers "
                 "natural-language questions about them, and raises ServiceNow "
                 "incidents for known critical/warning issue patterns.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(events.router)
app.include_router(query.router)
app.include_router(incidents.router)
app.include_router(ingest.router)
app.include_router(resolution.router)
app.include_router(resolution.kb_router)
app.include_router(auth.router)

@app.get("/api/health")
def health():
    return {"status": "ok", "env": settings.app_env, "servicenow_mode": settings.servicenow_mode}


@app.get("/api/issue-types")
def issue_types():
    return [{"issue_type": k, "label": v} for k, v in ISSUE_TYPE_LABELS.items()]
