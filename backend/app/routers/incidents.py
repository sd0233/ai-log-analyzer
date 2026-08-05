from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.auth import require_auth
from app.database import get_db
from app.models import Incident, IgnoredIssue, LogEvent
from app.schemas import (
    IncidentCreateRequest, IncidentCreateResponse, IncidentOut,
    IgnoreIssueRequest,
)
from app.issue_rules import ISSUE_TYPE_LABELS
from app.services import servicenow_service
from app.services.servicenow_service import ServiceNowError

router = APIRouter(prefix="/api/incidents", tags=["incidents"], dependencies=[Depends(require_auth)])


@router.get("", response_model=list[IncidentOut])
def list_incidents(db: Session = Depends(get_db)):
    return db.query(Incident).order_by(Incident.created_at.desc()).all()


@router.post("", response_model=IncidentCreateResponse)
def create_incident(payload: IncidentCreateRequest, db: Session = Depends(get_db)):
    # 1. Duplicate check: is there already an OPEN incident for this issue_type + host?
    existing = (
        db.query(Incident)
        .filter(
            Incident.issue_type == payload.issue_type,
            Incident.host == payload.host,
            Incident.status == "open",
        )
        .first()
    )
    if existing:
        return IncidentCreateResponse(
            created=False,
            duplicate=True,
            incident=IncidentOut.model_validate(existing),
            message=(
                f"An open incident already exists for this issue "
                f"({existing.servicenow_incident_number or 'pending'}) - not creating a duplicate."
            ),
        )

    label = ISSUE_TYPE_LABELS.get(payload.issue_type, payload.issue_type)
    description = payload.description or f"{label} detected on host {payload.host}"
    short_description = f"{label} on {payload.host}"

    try:
        incident_number = servicenow_service.create_incident(
            short_description=short_description,
            description=description,
        )
    except ServiceNowError as exc:
        return IncidentCreateResponse(
            created=False, duplicate=False, incident=None,
            message=f"Failed to create incident in ServiceNow: {exc}",
        )

    incident = Incident(
        log_event_id=payload.log_event_id,
        issue_type=payload.issue_type,
        host=payload.host,
        description=description,
        servicenow_incident_number=incident_number,
        status="open",
    )
    db.add(incident)
    db.commit()
    db.refresh(incident)

    return IncidentCreateResponse(
        created=True,
        duplicate=False,
        incident=IncidentOut.model_validate(incident),
        message=f"Incident {incident_number} created in ServiceNow.",
    )


@router.post("/ignore")
def ignore_issue(payload: IgnoreIssueRequest, db: Session = Depends(get_db)):
    existing = (
        db.query(IgnoredIssue)
        .filter(IgnoredIssue.issue_type == payload.issue_type, IgnoredIssue.host == payload.host)
        .first()
    )
    if existing:
        return {"ignored": True, "message": "Already marked as ignored."}

    db.add(IgnoredIssue(issue_type=payload.issue_type, host=payload.host, reason=payload.reason))
    db.commit()
    return {"ignored": True, "message": "Issue marked as ignored and hidden from the dashboard."}


@router.post("/unignore")
def unignore_issue(payload: IgnoreIssueRequest, db: Session = Depends(get_db)):
    db.query(IgnoredIssue).filter(
        IgnoredIssue.issue_type == payload.issue_type, IgnoredIssue.host == payload.host
    ).delete()
    db.commit()
    return {"ignored": False, "message": "Issue restored to the dashboard."}
