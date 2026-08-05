from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.auth import require_auth
from app.database import get_db
from app.models import Incident, KBArticle
from app.schemas import ResolutionSuggestion, ResolveIncidentRequest, ResolutionOut, KBArticleOut
from app.services import rca_service

router = APIRouter(prefix="/api/incidents", tags=["resolution"], dependencies=[Depends(require_auth)])


@router.get("/{incident_id}/suggestions", response_model=list[ResolutionSuggestion])
def get_suggestions(incident_id: int, db: Session = Depends(get_db)):
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(404, "Incident not found")
    return rca_service.suggest_resolution(db, incident.issue_type)


@router.post("/{incident_id}/resolve", response_model=ResolutionOut)
def resolve_incident(incident_id: int, payload: ResolveIncidentRequest, db: Session = Depends(get_db)):
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(404, "Incident not found")
    if incident.status == "closed":
        raise HTTPException(400, "Incident is already closed")

    resolution = rca_service.record_resolution(db, incident, payload.resolution_text)
    incident.status = "closed"
    db.commit()
    return resolution


kb_router = APIRouter(prefix="/api/kb", tags=["knowledge-base"])


@kb_router.get("", response_model=list[KBArticleOut])
def list_kb_articles(q: str | None = None, db: Session = Depends(get_db)):
    query = db.query(KBArticle)
    if q:
        like = f"%{q}%"
        query = query.filter((KBArticle.title.ilike(like)) | (KBArticle.content.ilike(like)))
    return query.order_by(KBArticle.updated_at.desc()).all()
