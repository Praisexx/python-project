"""
reporter.py - Incident summary report and alert system for LIIRS.
"""

import json
from collections import Counter
from pathlib import Path


# Alert thresholds
RESPONSE_TIME_THRESHOLD_MS = 800
ERROR_COUNT_THRESHOLD = 3


def build_summary(entries: list[dict]) -> dict:
    """Compute summary statistics from a list of parsed log entries."""
    if not entries:
        return {}

    total = len(entries)
    errors = [e for e in entries if e['level'] == 'ERROR']
    warnings = [e for e in entries if e['level'] == 'WARNING']
    response_times = [e['response_time_ms'] for e in entries]
    slowest = max(entries, key=lambda e: e['response_time_ms'])

    # Count errors per service to find the most error-prone one
    error_services = Counter(e['service'] for e in errors)
    most_error_prone = error_services.most_common(1)[0][0] if error_services else 'N/A'

    return {
        'total_entries': total,
        'total_errors': len(errors),
        'total_warnings': len(warnings),
        'average_response_time_ms': round(sum(response_times) / total, 2),
        'slowest_request': {
            'request_id': slowest['request_id'],
            'service': slowest['service'],
            'response_time_ms': slowest['response_time_ms'],
            'timestamp': slowest['timestamp'],
        },
        'most_error_prone_service': most_error_prone,
        'error_count_by_service': dict(error_services),
    }


def write_summary(summary: dict, output_dir: Path) -> Path:
    """Write the summary report as a JSON file. Returns the output path."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    out = output_dir / 'summary_report.json'

    with out.open('w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2)

    print(f"  Summary    -> {out}")
    return out


def print_summary(summary: dict) -> None:
    """Print a human-readable summary to the console."""
    if not summary:
        print("  No entries to summarise.")
        return

    slowest = summary['slowest_request']
    print("\n" + "=" * 50)
    print("  INCIDENT SUMMARY REPORT")
    print("=" * 50)
    print(f"  Total entries           : {summary['total_entries']}")
    print(f"  Total errors            : {summary['total_errors']}")
    print(f"  Total warnings          : {summary['total_warnings']}")
    print(f"  Avg response time       : {summary['average_response_time_ms']} ms")
    print(f"  Slowest request         : {slowest['request_id']} "
          f"({slowest['service']}, {slowest['response_time_ms']} ms)")
    print(f"  Most error-prone service: {summary['most_error_prone_service']}")
    print("=" * 50 + "\n")


def build_alerts(entries: list[dict]) -> list[str]:
    """
    Check entries against alert thresholds and return a list of alert messages.

    Alerts are raised for:
    - Any request with response time > RESPONSE_TIME_THRESHOLD_MS
    - Any service whose error count exceeds ERROR_COUNT_THRESHOLD
    """
    alerts = []

    # Response time alerts (per entry)
    for entry in entries:
        if entry['response_time_ms'] > RESPONSE_TIME_THRESHOLD_MS:
            alerts.append(
                f"ALERT: {entry['service']} exceeded response time threshold "
                f"(RequestID={entry['request_id']}, {entry['response_time_ms']}ms > {RESPONSE_TIME_THRESHOLD_MS}ms)"
            )

    # Error count alerts (per service)
    error_counts = Counter(e['service'] for e in entries if e['level'] == 'ERROR')
    for service, count in error_counts.items():
        if count > ERROR_COUNT_THRESHOLD:
            alerts.append(
                f"ALERT: {service} error count ({count}) exceeded threshold of {ERROR_COUNT_THRESHOLD}"
            )

    return alerts


def write_alerts(alerts: list[str], output_dir: Path) -> Path | None:
    """Write alerts to alerts.txt. Returns the output path, or None if no alerts."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    out = output_dir / 'alerts.txt'

    if not alerts:
        print("  No alerts triggered.")
        if out.exists():
            out.unlink()  # Remove stale alerts file if present
        return None

    with out.open('w', encoding='utf-8') as f:
        f.write('\n'.join(alerts) + '\n')

    print(f"  Alerts     -> {out}  ({len(alerts)} alert(s))")
    return out
