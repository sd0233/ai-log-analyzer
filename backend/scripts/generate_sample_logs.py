"""
Generates sample raw log files for Splunk, Geneos, and New Relic into
app/sample_logs/. Run from the backend/ directory:

    python scripts/generate_sample_logs.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.log_generators import splunk_generator, geneos_generator, newrelic_generator

OUT_DIR = Path(__file__).resolve().parent.parent / "app" / "sample_logs"


def main(n_per_source: int = 80):
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    splunk_lines = splunk_generator.generate(n_per_source, seed=1)
    geneos_lines = geneos_generator.generate(n_per_source, seed=2)
    newrelic_lines = newrelic_generator.generate(n_per_source, seed=3)

    (OUT_DIR / "splunk_sample.log").write_text("\n".join(splunk_lines) + "\n")
    (OUT_DIR / "geneos_sample.log").write_text("\n".join(geneos_lines) + "\n")
    (OUT_DIR / "newrelic_sample.log").write_text("\n".join(newrelic_lines) + "\n")

    print(f"Wrote {n_per_source} sample lines each to:")
    print(f"  {OUT_DIR / 'splunk_sample.log'}")
    print(f"  {OUT_DIR / 'geneos_sample.log'}")
    print(f"  {OUT_DIR / 'newrelic_sample.log'}")


if __name__ == "__main__":
    main()
