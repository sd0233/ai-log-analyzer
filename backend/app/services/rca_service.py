"""
Suggests how to resolve a given issue_type, and turns closed incidents into
reusable knowledge for next time. Three layers, checked in order of
specificity - the more specific source wins, but there's always a fallback:

  1. A KBArticle for this issue_type, if one has been built up already
  2. Recent past Resolutions for this issue_type (what actually fixed it
     before, even before a KB article exists)
  3. GENERAL_GUIDANCE - static first-response guidance, always available
"""
from sqlalchemy.orm import Session

from app.models import KBArticle, Resolution, Incident
from app.issue_rules import ISSUE_TYPE_LABELS, GENERAL_GUIDANCE


def suggest_resolution(db: Session, issue_type: str) -> list[dict]:
    suggestions = []

    kb = db.query(KBArticle).filter(KBArticle.issue_type == issue_type).first()
    if kb:
        suggestions.append({"source": "knowledge_base", "text": kb.content, "confidence": "high"})

    past = (
        db.query(Resolution)
        .filter(Resolution.issue_type == issue_type)
        .order_by(Resolution.created_at.desc())
        .limit(3)
        .all()
    )
    for r in past:
        suggestions.append({
            "source": "past_incident", "text": r.resolution_text,
            "confidence": "medium", "resolved_on_host": r.host,
        })

    if issue_type in GENERAL_GUIDANCE:
        suggestions.append({"source": "general_guidance", "text": GENERAL_GUIDANCE[issue_type], "confidence": "low"})

    return suggestions


def record_resolution(db: Session, incident: Incident, resolution_text: str) -> Resolution:
    """
    Called when an incident is closed. Stores the raw resolution history,
    and creates or refreshes the KB article for this issue_type so future
    occurrences (on any host) benefit from what was just learned.
    """
    resolution = Resolution(
        incident_id=incident.id, issue_type=incident.issue_type,
        host=incident.host, resolution_text=resolution_text,
    )
    db.add(resolution)

    kb = db.query(KBArticle).filter(KBArticle.issue_type == incident.issue_type).first()
    label = ISSUE_TYPE_LABELS.get(incident.issue_type, incident.issue_type)
    if kb:
        kb.content = resolution_text
        kb.source_incident_id = incident.id
        kb.times_reused += 1
    else:
        kb = KBArticle(
            issue_type=incident.issue_type, title=label,
            content=resolution_text, source_incident_id=incident.id, times_reused=0,
        )
        db.add(kb)

    db.commit()
    db.refresh(resolution)
    return resolution
