"""
Normalizes raw log lines from Splunk, Geneos, and New Relic into a single
common schema (source, host, environment, severity, issue_type, message,
raw_log, event_timestamp) ready to insert as a LogEvent row.

Each source has its own quirky wire format; this module hides that so the
rest of the app never has to know the difference between them.
"""
import json
import re
from datetime import datetime

from app.issue_rules import classify_message

_SEVERITY_MAP = {
    "ERROR": "CRITICAL", "CRITICAL": "CRITICAL",
    "WARN": "WARNING", "WARNING": "WARNING",
    "INFO": "INFO", "OK": "INFO",
}


def _finalize(source: str, host: str, environment: str, native_level: str,
              message: str, raw_log: str, event_timestamp: datetime) -> dict:
    issue_type, rule_severity = classify_message(message)
    severity = rule_severity or _SEVERITY_MAP.get(native_level.upper(), "INFO")
    return {
        "source": source,
        "host": host,
        "environment": environment,
        "severity": severity,
        "issue_type": issue_type,
        "message": message,
        "raw_log": raw_log,
        "event_timestamp": event_timestamp,
    }


# ---- Splunk ---------------------------------------------------------------
# <ISO ts> host=<h> index=<env> sourcetype=app_log level=<LVL> message="<msg>"
_SPLUNK_RE = re.compile(
    r'^(?P<ts>\S+)\s+host=(?P<host>\S+)\s+index=(?P<env>\S+)\s+'
    r'sourcetype=\S+\s+level=(?P<level>\S+)\s+message="(?P<message>.*)"$'
)


def parse_splunk_line(line: str) -> dict | None:
    m = _SPLUNK_RE.match(line.strip())
    if not m:
        return None
    ts = datetime.strptime(m.group("ts")[:26], "%Y-%m-%dT%H:%M:%S.%f")
    return _finalize(
        source="splunk", host=m.group("host"), environment=m.group("env"),
        native_level=m.group("level"), message=m.group("message"),
        raw_log=line.strip(), event_timestamp=ts,
    )


# ---- Geneos -----------------------------------------------------------
# <ts> | SEVERITY=<s> | PROBE=<h> | DATAVIEW=<d> | ENV=<e> | MESSAGE=<msg>
def parse_geneos_line(line: str) -> dict | None:
    parts = [p.strip() for p in line.strip().split("|")]
    if len(parts) != 6:
        return None
    ts = datetime.strptime(parts[0], "%Y-%m-%d %H:%M:%S")
    fields = {}
    for p in parts[1:]:
        if "=" in p:
            k, v = p.split("=", 1)
            fields[k.strip()] = v.strip()
    return _finalize(
        source="geneos", host=fields.get("PROBE", "unknown"),
        environment=fields.get("ENV", "unknown"),
        native_level=fields.get("SEVERITY", "INFO"),
        message=fields.get("MESSAGE", ""),
        raw_log=line.strip(), event_timestamp=ts,
    )


# ---- New Relic --------------------------------------------------------
# JSON line: {"timestamp": "...Z", "hostname": "...", "level": "...", ...}
def parse_newrelic_line(line: str) -> dict | None:
    line = line.strip()
    if not line:
        return None
    record = json.loads(line)
    ts = datetime.strptime(record["timestamp"], "%Y-%m-%dT%H:%M:%SZ")
    return _finalize(
        source="newrelic", host=record.get("hostname", "unknown"),
        environment=record.get("environment", "unknown"),
        native_level=record.get("level", "info"),
        message=record.get("message", ""),
        raw_log=line, event_timestamp=ts,
    )


PARSERS = {
    "splunk": parse_splunk_line,
    "geneos": parse_geneos_line,
    "newrelic": parse_newrelic_line,
}


def normalize_file(path: str, source: str) -> list[dict]:
    parser = PARSERS[source]
    events = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                parsed = parser(line)
                if parsed:
                    events.append(parsed)
            except Exception:
                # Skip malformed lines rather than aborting the whole ingest run
                continue
    return events
def parse_generic_line(line: str, host: str) -> dict | None:
    """
    Fallback for log lines that don't match any known structured format.
    Treats the whole line as the message; still runs it through the issue
    classifier, since that only needs message text, not a particular shape.
    """
    line = line.strip()
    if not line:
        return None
    return _finalize(
        source="uploaded", host=host, environment=None,
        native_level="INFO", message=line, raw_log=line,
        event_timestamp=datetime.utcnow(),
    )


def normalize_lines(lines: list[str], source: str | None, host: str) -> list[dict]:
    """
    Normalizes an arbitrary list of raw lines (e.g. from an ad-hoc upload).
    If `source` is a known format, uses its dedicated parser. Otherwise
    falls back to the generic line-by-line parser.
    """
    events = []
    if source and source in PARSERS:
        parser = PARSERS[source]
        for line in lines:
            if not line.strip():
                continue
            try:
                parsed = parser(line)
                if parsed:
                    events.append(parsed)
            except Exception:
                continue
    else:
        for line in lines:
            parsed = parse_generic_line(line, host)
            if parsed:
                events.append(parsed)
    return events