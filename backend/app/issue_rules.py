"""
Defines the fixed set of issue types the dashboard tracks, the keywords/
patterns used to detect them in a raw log message, and the severity each
one is treated as. This is the single place to add a new issue type.
"""

# Order matters: first matching rule wins.
ISSUE_RULES = [
    {"issue_type": "database_connection", "severity": "CRITICAL",
     "keywords": ["database connection", "db connection failed", "connection to database", "db timeout"]},
    {"issue_type": "ssl_error", "severity": "CRITICAL",
     "keywords": ["ssl error", "ssl handshake", "certificate verify failed", "ssl certificate"]},
    {"issue_type": "port_443", "severity": "WARNING",
     "keywords": ["port 443", ":443", "https connection refused"]},
    {"issue_type": "connection_failed", "severity": "CRITICAL",
     "keywords": ["connection failed", "connection refused", "connection reset", "unable to connect"]},
    {"issue_type": "out_of_memory_error", "severity": "CRITICAL",
     "keywords": ["outofmemoryerror", "out of memory", "oom killed", "java heap space"]},
    {"issue_type": "http_500", "severity": "CRITICAL",
     "keywords": ["http 500", "http/1.1 500", "status 500", "internal server error"]},
    {"issue_type": "http_503", "severity": "CRITICAL",
     "keywords": ["http 503", "status 503", "service unavailable"]},
    {"issue_type": "http_504", "severity": "WARNING",
     "keywords": ["http 504", "status 504", "gateway timeout"]},
    {"issue_type": "authentication_failed", "severity": "WARNING",
     "keywords": ["authentication failed", "auth failed", "login failed", "invalid credentials", "unauthorized"]},
    {"issue_type": "disk_space_low", "severity": "WARNING",
     "keywords": ["disk space low", "disk usage", "no space left on device", "low disk space"]},
]

ISSUE_TYPE_LABELS = {
    "database_connection": "Database Connection Issue",
    "ssl_error": "SSL Error",
    "port_443": "Port 443 Issue",
    "connection_failed": "Connection Failed",
    "out_of_memory_error": "Out Of Memory Error",
    "http_500": "HTTP 500",
    "http_503": "HTTP 503",
    "http_504": "HTTP 504",
    "authentication_failed": "Authentication Failed",
    "disk_space_low": "Disk Space Low",
}


def classify_message(message: str):
    """
    Returns (issue_type, severity) for a raw log message, or (None, None)
    if it doesn't match any tracked issue keyword.
    """
    lowered = message.lower()
    for rule in ISSUE_RULES:
        for kw in rule["keywords"]:
            if kw in lowered:
                return rule["issue_type"], rule["severity"]
    return None, None
