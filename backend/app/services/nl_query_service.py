"""
Translates a natural-language question about the logs (e.g. "show me all
critical SSL errors on checkout-api in the last 6 hours") into a set of
structured filters, runs it against the SQLite log_events table, and
produces a plain-English answer summarizing what was found.

If OPENAI_API_KEY is not configured, falls back to a simple keyword-based
filter extraction so the feature still works end-to-end without an API key
(useful for local demos / MVP review).
"""
import json
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.config import settings
from app.models import LogEvent
from app.issue_rules import ISSUE_TYPE_LABELS

_SEVERITIES = ["CRITICAL", "WARNING", "INFO"]

_FUNCTION_SCHEMA = {
    "name": "extract_log_filters",
    "description": "Extract structured filters from a natural language question about application logs.",
    "parameters": {
        "type": "object",
        "properties": {
            "severity": {"type": ["string", "null"], "enum": _SEVERITIES + [None]},
            "issue_type": {"type": ["string", "null"], "enum": list(ISSUE_TYPE_LABELS.keys()) + [None]},
            "source": {"type": ["string", "null"], "enum": ["splunk", "geneos", "newrelic", None]},
            "host": {"type": ["string", "null"]},
            "keyword": {"type": ["string", "null"], "description": "Free text keyword to search in the log message"},
            "since_hours": {"type": ["number", "null"], "description": "How many hours back to look, if mentioned"},
        },
        "required": [],
    },
}


def _extract_filters_with_openai(question: str) -> dict:
    from openai import OpenAI
    client = OpenAI(api_key=settings.openai_api_key)
    response = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": "You extract structured search filters from questions about log data."},
            {"role": "user", "content": question},
        ],
        tools=[{"type": "function", "function": _FUNCTION_SCHEMA}],
        tool_choice={"type": "function", "function": {"name": "extract_log_filters"}},
    )
    tool_call = response.choices[0].message.tool_calls[0]
    return json.loads(tool_call.function.arguments)


def _extract_filters_fallback(question: str) -> dict:
    """Keyword-based extraction used when no OpenAI key is configured."""
    q = question.lower()
    filters: dict = {"severity": None, "issue_type": None, "source": None,
                      "host": None, "keyword": None, "since_hours": None}

    for sev in _SEVERITIES:
        if sev.lower() in q:
            filters["severity"] = sev
            break

    for issue_type, label in ISSUE_TYPE_LABELS.items():
        if issue_type in q or issue_type.replace("_", " ") in q or label.lower() in q:
            filters["issue_type"] = issue_type
            break

    for src in ["splunk", "geneos", "newrelic"]:
        if src in q:
            filters["source"] = src
            break

    if "last hour" in q:
        filters["since_hours"] = 1
    elif "24 hour" in q or "today" in q or "last day" in q:
        filters["since_hours"] = 24
    elif "6 hour" in q:
        filters["since_hours"] = 6

    if filters["issue_type"] is None and filters["severity"] is None:
        # Nothing structured recognized - treat the whole question as a free keyword search
        filters["keyword"] = question

    return filters


def extract_filters(question: str) -> dict:
    if settings.openai_api_key:
        try:
            return _extract_filters_with_openai(question)
        except Exception:
            # Fail gracefully to the offline fallback rather than erroring the request
            return _extract_filters_fallback(question)
    return _extract_filters_fallback(question)


def run_query(db: Session, question: str):
    filters = extract_filters(question)
    query = db.query(LogEvent)

    if filters.get("severity"):
        query = query.filter(LogEvent.severity == filters["severity"])
    if filters.get("issue_type"):
        query = query.filter(LogEvent.issue_type == filters["issue_type"])
    if filters.get("source"):
        query = query.filter(LogEvent.source == filters["source"])
    if filters.get("host"):
        query = query.filter(LogEvent.host.ilike(f'%{filters["host"]}%'))
    if filters.get("keyword"):
        kw = f'%{filters["keyword"]}%'
        query = query.filter(or_(LogEvent.message.ilike(kw), LogEvent.raw_log.ilike(kw)))
    if filters.get("since_hours"):
        cutoff = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=filters["since_hours"])
        query = query.filter(LogEvent.event_timestamp >= cutoff)

    results = query.order_by(LogEvent.event_timestamp.desc()).limit(200).all()
    answer = _build_answer(question, filters, results)
    return filters, results, answer


def _build_answer(question: str, filters: dict, results: list) -> str:
    if settings.openai_api_key:
        try:
            return _build_answer_with_openai(question, results)
        except Exception:
            pass
    return _build_answer_fallback(filters, results)


def _build_answer_with_openai(question: str, results: list) -> str:
    from openai import OpenAI
    client = OpenAI(api_key=settings.openai_api_key)
    sample = [
        f'- [{r.severity}] {r.host} ({r.source}): {r.message}' for r in results[:15]
    ]
    prompt = (
        f'Question: {question}\n\n'
        f'Matching log events ({len(results)} total, showing up to 15):\n' + "\n".join(sample) +
        "\n\nWrite a concise 2-4 sentence plain-English answer summarizing what was found."
    )
    response = client.chat.completions.create(
        model=settings.openai_model,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content.strip()


def _build_answer_fallback(filters: dict, results: list) -> str:
    if not results:
        return "No matching log events were found for that query."
    hosts = sorted({r.host for r in results})
    issue_types = sorted({ISSUE_TYPE_LABELS.get(r.issue_type, r.issue_type) for r in results if r.issue_type})
    parts = [f"Found {len(results)} matching log event(s)."]
    if issue_types:
        parts.append(f"Issue types: {', '.join(issue_types)}.")
    parts.append(f"Affected hosts: {', '.join(hosts[:8])}{'...' if len(hosts) > 8 else ''}.")
    return " ".join(parts)
