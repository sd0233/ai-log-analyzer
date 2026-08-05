
from app.auth import require_auth
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models import LogEvent, Incident, IgnoredIssue
from app.schemas import LogEventOut, IssueGroupOut

router = APIRouter(prefix="/api/events", tags=["events"], dependencies=[Depends(require_auth)])


@router.get("/raw", response_model=list[LogEventOut])
def list_raw_events(
    severity: Optional[str] = None,
    source: Optional[str] = None,
    limit: int = Query(100, le=500),
    db: Session = Depends(get_db),
):
    query = db.query(LogEvent)
    if severity:
        query = query.filter(LogEvent.severity == severity.upper())
    if source:
        query = query.filter(LogEvent.source == source.lower())
    return query.order_by(LogEvent.event_timestamp.desc()).limit(limit).all()


@router.get("/issues", response_model=list[IssueGroupOut])
def list_issue_groups(
    include_ignored: bool = False,
    db: Session = Depends(get_db),
):
    """
    Returns critical/warning log events grouped by (issue_type, host) -
    this is what powers the "Critical & Warning Events" dashboard tab.
    """
    events = (
        db.query(LogEvent)
        .filter(LogEvent.issue_type.isnot(None))
        .filter(LogEvent.severity.in_(["CRITICAL", "WARNING"]))
        .filter(LogEvent.ignored.is_(False))
        .order_by(LogEvent.event_timestamp.desc())
        .all()
    )

    open_incident_keys = {
        (i.issue_type, i.host)
        for i in db.query(Incident).filter(Incident.status == "open").all()
    }
    ignored_keys = {
        (i.issue_type, i.host) for i in db.query(IgnoredIssue).all()
    }

    groups: dict[tuple, dict] = {}
    for e in events:
        key = (e.issue_type, e.host)
        if key not in groups:
            groups[key] = {
                "issue_type": e.issue_type,
                "host": e.host,
                "severity": e.severity,
                "count": 0,
                "latest_message": e.message,
                "latest_timestamp": e.event_timestamp,
                "has_open_incident": key in open_incident_keys,
                "is_ignored": key in ignored_keys,
                "sample_log_event_id": e.id,
            }
        groups[key]["count"] += 1

    result = list(groups.values())
    if not include_ignored:
        result = [g for g in result if not g["is_ignored"]]

    result.sort(key=lambda g: g["latest_timestamp"], reverse=True)
    return result
