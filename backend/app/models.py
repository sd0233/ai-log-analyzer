from datetime import datetime, timezone

from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Boolean, ForeignKey
)
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class LogEvent(Base):
    """
    A single normalized log line, regardless of which monitoring tool it
    originally came from (Splunk / Geneos / New Relic).
    """
    __tablename__ = "log_events"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String(32), nullable=False, index=True)       # splunk | geneos | newrelic
    host = Column(String(128), nullable=False, index=True)
    environment = Column(String(64), nullable=True)
    severity = Column(String(16), nullable=False, index=True)     # INFO | WARNING | CRITICAL | ERROR
    issue_type = Column(String(64), nullable=True, index=True)    # e.g. ssl_error, http_500, disk_space_low
    message = Column(Text, nullable=False)
    raw_log = Column(Text, nullable=False)
    event_timestamp = Column(DateTime, nullable=False, index=True)
    ignored = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)

    incidents = relationship("Incident", back_populates="log_event")


class Incident(Base):
    """
    An incident raised (or attempted) against one or more log events that
    share the same issue signature (issue_type + host).
    """
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)
    log_event_id = Column(Integer, ForeignKey("log_events.id"), nullable=True)
    issue_type = Column(String(64), nullable=False, index=True)
    host = Column(String(128), nullable=False, index=True)
    description = Column(Text, nullable=False)
    servicenow_incident_number = Column(String(32), nullable=True)
    status = Column(String(16), default="open", nullable=False)  # open | closed
    created_at = Column(DateTime, default=utcnow, nullable=False)

    log_event = relationship("LogEvent", back_populates="incidents")


class IgnoredIssue(Base):
    """
    Tracks issue signatures (issue_type + host) the user chose to ignore,
    so they stop surfacing as actionable in the dashboard.
    """
    __tablename__ = "ignored_issues"

    id = Column(Integer, primary_key=True, index=True)
    issue_type = Column(String(64), nullable=False, index=True)
    host = Column(String(128), nullable=False, index=True)
    reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utcnow, nullable=False)


class KBArticle(Base):
    """
    A knowledge-base entry for a given issue_type - built up automatically
    the first time an incident of that type is resolved, and reusable for
    every future occurrence of the same issue_type, on any host.
    """
    __tablename__ = "kb_articles"

    id = Column(Integer, primary_key=True, index=True)
    issue_type = Column(String(64), nullable=False, unique=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    source_incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=True)
    times_reused = Column(Integer, default=0, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)


class Resolution(Base):
    """
    One resolution record per closed incident - what actually fixed it.
    This is the raw history KBArticle entries get built/updated from.
    """
    __tablename__ = "resolutions"

    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=False)
    issue_type = Column(String(64), nullable=False, index=True)
    host = Column(String(128), nullable=False)
    resolution_text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=utcnow, nullable=False)