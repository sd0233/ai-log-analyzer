"""
Given a handful of raw log lines from an ad-hoc upload, figures out which
known source format (if any) they match, so the person uploading doesn't
have to know or declare which tool produced the log.
"""
from app.services.log_parser import PARSERS


def detect_format(sample_lines: list[str]) -> str | None:
    """
    Tries each known parser against a sample of lines; returns the source
    name whose parser successfully parses the most lines, if at least half
    the sample matches. Returns None if nothing matches well enough - the
    caller should fall back to the generic parser.
    """
    sample_lines = [l for l in sample_lines if l.strip()][:20]
    if not sample_lines:
        return None

    best_source, best_ratio = None, 0.0
    for source, parser in PARSERS.items():
        hits = 0
        for line in sample_lines:
            try:
                if parser(line):
                    hits += 1
            except Exception:
                continue
        ratio = hits / len(sample_lines)
        if ratio > best_ratio:
            best_source, best_ratio = source, ratio

    return best_source if best_ratio >= 0.5 else None
