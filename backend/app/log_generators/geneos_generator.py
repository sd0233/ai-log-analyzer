"""
Generates sample logs in a Geneos-style alert/dataview export format:
    <timestamp> | SEVERITY=<sev> | PROBE=<host> | DATAVIEW=<dataview> | ENV=<env> | MESSAGE=<message>
"""
import random
from app.log_generators.sample_data import build_event

_LEVEL_TO_GENEOS_SEVERITY = {"INFO": "OK", "WARN": "WARNING", "ERROR": "CRITICAL"}
_DATAVIEWS = ["ProcessMonitor", "DiskUsage", "Connectivity", "AppHealth", "Authentication"]


def generate(n: int = 60, seed: int = 2) -> list[str]:
    rng = random.Random(seed)
    lines = []
    for _ in range(n):
        e = build_event(rng)
        ts = e["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
        severity = _LEVEL_TO_GENEOS_SEVERITY[e["level"]]
        dataview = rng.choice(_DATAVIEWS)
        line = (
            f'{ts} | SEVERITY={severity} | PROBE={e["host"]} | '
            f'DATAVIEW={dataview} | ENV={e["environment"]} | MESSAGE={e["message"]}'
        )
        lines.append(line)
    lines.sort()
    return lines


if __name__ == "__main__":
    for line in generate(10):
        print(line)
