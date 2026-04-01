"""
transformer.py - Data transformation for LIIRS.
Converts parsed log entries into CSV and JSON output files.
"""

import csv
import json
from pathlib import Path


CSV_FIELDS = ['timestamp', 'service', 'level', 'request_id', 'response_time_ms', 'message']


def to_csv(entries: list[dict], output_path: Path) -> Path:
    """Write log entries to a CSV file. Returns the output path."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(entries)

    print(f"  CSV saved  -> {output_path}")
    return output_path


def to_json(entries: list[dict], output_path: Path) -> Path:
    """Write log entries to a JSON file as an array of objects. Returns the output path."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open('w', encoding='utf-8') as f:
        json.dump(entries, f, indent=2)

    print(f"  JSON saved -> {output_path}")
    return output_path


def transform(entries: list[dict], output_dir: Path, fmt: str = 'both') -> None:
    """
    Transform parsed entries into the requested output format(s).

    Args:
        entries:    List of parsed log entry dicts.
        output_dir: Directory where output files will be written.
        fmt:        'csv', 'json', or 'both' (default).
    """
    output_dir = Path(output_dir)

    if fmt in ('csv', 'both'):
        to_csv(entries, output_dir / 'logs.csv')
    if fmt in ('json', 'both'):
        to_json(entries, output_dir / 'logs.json')
