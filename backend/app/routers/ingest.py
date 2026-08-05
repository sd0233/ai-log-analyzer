from typing import Optional
from app.auth import require_auth
from fastapi import APIRouter, Depends, Form, File, UploadFile, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import LogEvent, Incident, IgnoredIssue
from app.schemas import IngestUploadResponse
from app.services.log_parser import normalize_lines, PARSERS
from app.services.format_detector import detect_format

router = APIRouter(prefix="/api/ingest", tags=["ingest"], dependencies=[Depends(require_auth)])


@router.post("/upload", response_model=IngestUploadResponse)
async def upload_logs(
    host: str = Form(...),
    source: Optional[str] = Form(None),
    raw_text: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    if file is not None:
        content = (await file.read()).decode("utf-8", errors="ignore")
    elif raw_text:
        content = raw_text
    else:
        raise HTTPException(400, "Provide either a file or raw_text")

    lines = content.splitlines()
    total_lines = len([l for l in lines if l.strip()])
    if total_lines == 0:
        raise HTTPException(400, "No log lines found in the input")

    if source and source not in PARSERS:
        raise HTTPException(400, f"Unknown source '{source}'. Valid: {list(PARSERS.keys())}")

    detected = source or detect_format(lines)
    events = normalize_lines(lines, detected, host)

    inserted = []
    for e in events:
        log_event = LogEvent(**e)
        db.add(log_event)
        inserted.append(log_event)
    db.commit()
    for le in inserted:
        db.refresh(le)

    open_incident_keys = {
        (i.issue_type, i.host)
        for i in db.query(Incident).filter(Incident.status == "open").all()
    }
    ignored_keys = {(i.issue_type, i.host) for i in db.query(IgnoredIssue).all()}

    groups: dict[tuple, dict] = {}
    for le in inserted:
        if not le.issue_type or le.severity not in ("CRITICAL", "WARNING"):
            continue
        key = (le.issue_type, le.host)
        if key not in groups:
            groups[key] = {
                "issue_type": le.issue_type,
                "host": le.host,
                "severity": le.severity,
                "count": 0,
                "latest_message": le.message,
                "latest_timestamp": le.event_timestamp,
                "has_open_incident": key in open_incident_keys,
                "is_ignored": key in ignored_keys,
                "sample_log_event_id": le.id,
            }
        groups[key]["count"] += 1

    return IngestUploadResponse(
        format_detected=detected or "generic (unrecognized format)",
        total_lines=total_lines,
        parsed_count=len(inserted),
        issue_count=sum(g["count"] for g in groups.values()),
        groups=list(groups.values()),
    )