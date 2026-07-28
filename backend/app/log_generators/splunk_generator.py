"""
Generates sample logs in a Splunk-style export format:
    <ISO timestamp> host=<host> index=<env> sourcetype=app_log level=<LEVEL> message="<message>"
"""
import random
from app.log_generators.sample_data import build_event


def generate(n: int = 60, seed: int = 1) -> list[str]:
    rng = random.Random(seed)
    lines = []
    for _ in range(n):
        e = build_event(rng)
        ts = e["timestamp"].strftime("%Y-%m-%dT%H:%M:%S.%f%z")
        line = (
            f'{ts} host={e["host"]} index={e["environment"]} '
            f'sourcetype=app_log level={e["level"]} message="{e["message"]}"'
        )
        lines.append(line)
    lines.sort()
    return lines


if __name__ == "__main__":
    for line in generate(10):
        print(line)
