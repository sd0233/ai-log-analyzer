from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class LogEventOut(BaseModel):
    id: int
    source: str
    host: str
    environment: Optional[str] = None
    severity: str
    issue_type: Optional[str] = None
    message: str
    raw_log: str
    event_timestamp: datetime
    ignored: bool

    class Config:
        from_attributes = True


class IssueGroupOut(BaseModel):
    issue_type: str
    host: str
    severity: str
    count: int
    latest_message: str
    latest_timestamp: datetime
    has_open_incident: bool
    is_ignored: bool
    sample_log_event_id: int


class NLQueryRequest(BaseModel):
    question: str


class NLQueryResponse(BaseModel):
    question: str
    interpreted_filters: dict
    result_count: int
    results: List[LogEventOut]
    answer: str


class IncidentCreateRequest(BaseModel):
    issue_type: str
    host: str
    log_event_id: Optional[int] = None
    description: Optional[str] = None


class IncidentOut(BaseModel):
    id: int
    issue_type: str
    host: str
    description: str
    servicenow_incident_number: Optional[str] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class IncidentCreateResponse(BaseModel):
    created: bool
    duplicate: bool
    incident: Optional[IncidentOut] = None
    message: str


class IgnoreIssueRequest(BaseModel):
    issue_type: str
    host: str
    reason: Optional[str] = None

class IngestUploadResponse(BaseModel):
    format_detected: str
    total_lines: int
    parsed_count: int
    issue_count: int
    groups: List[IssueGroupOut]