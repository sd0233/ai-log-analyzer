import random
from datetime import datetime, timedelta, timezone

HOSTS = [
    "app-server-01", "app-server-02", "app-server-03",
    "auth-service-01", "checkout-api-01", "payments-api-02",
    "db-primary-01", "db-replica-02", "gateway-edge-01",
]

ENVIRONMENTS = ["prod", "staging"]

# (issue_type, message_templates) - message text intentionally contains the
# keywords defined in app/issue_rules.py so the normalizer can classify them.
ISSUE_MESSAGES = {
    "database_connection": [
        "Database connection failed: timeout after 30s connecting to {host}",
        "Unable to establish database connection to primary replica",
        "DB connection pool exhausted, connection to database refused",
    ],
    "ssl_error": [
        "SSL handshake failed for upstream service checkout-api",
        "SSL certificate verify failed: certificate has expired",
        "SSL error while negotiating TLS session with client",
    ],
    "port_443": [
        "HTTPS connection refused on port 443 from load balancer",
        "Timeout establishing connection on port 443",
    ],
    "connection_failed": [
        "Connection failed to downstream service payments-api",
        "Connection refused: upstream server not accepting connections",
        "Connection reset by peer while streaming response",
    ],
    "out_of_memory_error": [
        "java.lang.OutOfMemoryError: Java heap space",
        "Process killed: out of memory (OOM killed) on container",
        "OutOfMemoryError while processing batch job #{n}",
    ],
    "http_500": [
        "GET /api/orders HTTP/1.1 500 Internal Server Error",
        "POST /api/checkout returned status 500",
        "Unhandled exception resulted in HTTP 500 response",
    ],
    "http_503": [
        "GET /api/inventory HTTP/1.1 503 Service Unavailable",
        "Upstream returned status 503, service unavailable",
    ],
    "http_504": [
        "GET /api/reports HTTP/1.1 504 Gateway Timeout",
        "Upstream request timed out, status 504",
    ],
    "authentication_failed": [
        "Authentication failed for user 'svc_reporting': invalid credentials",
        "Login failed: unauthorized access attempt from 10.0.4.{n}",
        "Auth failed - token expired for session {n}",
    ],
    "disk_space_low": [
        "Disk space low on /var partition (92% used)",
        "Disk usage on /data exceeded threshold: 95% used",
        "No space left on device: /var/log",
    ],
}

NORMAL_MESSAGES = [
    "Health check passed for service",
    "Scheduled job completed successfully in {n}ms",
    "User session started",
    "Cache refreshed successfully",
    "Request processed successfully in {n}ms",
    "Backup completed successfully",
    "Config reloaded without errors",
]


def random_timestamp(hours_back: int = 24) -> datetime:
    now = datetime.now(timezone.utc)
    delta = timedelta(
        seconds=random.randint(0, hours_back * 3600)
    )
    return now - delta


def build_event(rng: random.Random):
    """
    Returns a dict describing one synthetic event: host, env, level,
    message, timestamp. ~35% of generated events are one of the tracked
    issues, the rest are normal INFO noise, so the dashboard looks realistic.
    """
    host = rng.choice(HOSTS)
    env = rng.choice(ENVIRONMENTS)
    ts = random_timestamp()
    n = rng.randint(1, 999)

    if rng.random() < 0.35:
        issue_type = rng.choice(list(ISSUE_MESSAGES.keys()))
        template = rng.choice(ISSUE_MESSAGES[issue_type])
        message = template.format(host=host, n=n)
        level = "ERROR" if issue_type in (
            "database_connection", "ssl_error", "connection_failed",
            "out_of_memory_error", "http_500", "http_503",
        ) else "WARN"
    else:
        message = rng.choice(NORMAL_MESSAGES).format(n=n)
        level = "INFO"

    return {
        "host": host,
        "environment": env,
        "level": level,
        "message": message,
        "timestamp": ts,
    }
