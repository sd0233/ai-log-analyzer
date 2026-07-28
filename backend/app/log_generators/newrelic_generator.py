"""
Generates sample logs in a New Relic-style JSON-lines export format, one
JSON object per line, matching New Relic's log attribute conventions.
"""
import json
import random
from app.log_generators.sample_data import build_event

_LEVEL_MAP = {"INFO": "info", "WARN": "warning", "ERROR": "error"}
_SERVICES = ["checkout-api", "payments-api", "auth-service", "gateway-edge", "orders-api"]


def generate(n: int = 60, seed: int = 3) -> list[str]:
    rng = random.Random(seed)
    lines = []
    for _ in range(n):
        e = build_event(rng)
        record = {
            "timestamp": e["timestamp"].strftime("%Y-%m-%dT%H:%M:%SZ"),
            "hostname": e["host"],
            "level": _LEVEL_MAP[e["level"]],
            "message": e["message"],
            "service.name": rng.choice(_SERVICES),
            "environment": e["environment"],
        }
        lines.append(json.dumps(record))
    lines.sort()
    return lines


if __name__ == "__main__":
    for line in generate(10):
        print(line)
