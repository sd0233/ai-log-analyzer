"""
Reads the sample log files from app/sample_logs/, normalizes each line into
the common LogEvent schema, and inserts them into SQLite. Run from the
backend/ directory:

    python scripts/ingest_logs.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import Base, engine, SessionLocal
from app.models import LogEvent
from app.services.log_parser import normalize_file

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "app" / "sample_logs"

SOURCES = {
    "splunk": SAMPLE_DIR / "splunk_sample.log",
    "geneos": SAMPLE_DIR / "geneos_sample.log",
    "newrelic": SAMPLE_DIR / "newrelic_sample.log",
}


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    total = 0
    try:
        for source, path in SOURCES.items():
            if not path.exists():
                print(f"Skipping {source}: {path} not found. Run generate_sample_logs.py first.")
                continue
            events = normalize_file(str(path), source)
            for e in events:
                db.add(LogEvent(**e))
            db.commit()
            print(f"Ingested {len(events)} events from {source}")
            total += len(events)
    finally:
        db.close()
    print(f"Total events ingested: {total}")


if __name__ == "__main__":
    main()
