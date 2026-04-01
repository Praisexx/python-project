"""
parser.py - Log file parsing engine for LIIRS.
Reads .txt / .log files and extracts structured log entries using regex.
"""

import re
from pathlib import Path


# Matches: YYYY-MM-DD HH:MM:SS LEVEL service-name RequestID=xxx ResponseTime=NNNms message
LOG_PATTERN = re.compile(
    r'^(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+'
    r'(?P<level>INFO|ERROR|WARNING|DEBUG|CRITICAL)\s+'
    r'(?P<service>\S+)\s+'
    r'RequestID=(?P<request_id>\S+)\s+'
    r'ResponseTime=(?P<response_time>\d+)ms\s+'
    r'(?P<message>.+)$'
)


def parse_line(line: str) -> dict | None:
    """Parse a single log line. Returns a dict or None if the line doesn't match."""
    match = LOG_PATTERN.match(line.strip())
    if not match:
        return None
    return {
        'timestamp': match.group('timestamp'),
        'level': match.group('level'),
        'service': match.group('service'),
        'request_id': match.group('request_id'),
        'response_time_ms': int(match.group('response_time')),
        'message': match.group('message'),
    }


def parse_file(filepath: str | Path) -> list[dict]:
    """
    Parse all valid log entries from a single file.
    Skips blank lines and lines that don't match the expected format.
    """
    filepath = Path(filepath)
    entries = []
    skipped = 0

    try:
        with filepath.open('r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, start=1):
                if not line.strip():
                    continue
                entry = parse_line(line)
                if entry:
                    entries.append(entry)
                else:
                    skipped += 1
                    print(f"  [WARN] Skipping unrecognised line {line_num} in {filepath.name}: {line.rstrip()!r}")
    except FileNotFoundError:
        raise FileNotFoundError(f"Log file not found: {filepath}")
    except PermissionError:
        raise PermissionError(f"Permission denied reading: {filepath}")

    return entries


def parse_input(path: str | Path) -> list[dict]:
    """
    Accept either a single log file or a directory of .txt/.log files.
    Returns a combined list of all parsed log entries.
    """
    path = Path(path)

    if path.is_dir():
        log_files = sorted(path.glob('*.log')) + sorted(path.glob('*.txt'))
        if not log_files:
            raise ValueError(f"No .log or .txt files found in directory: {path}")
        print(f"Found {len(log_files)} file(s) in '{path}':")
        all_entries = []
        for f in log_files:
            print(f"  Parsing {f.name}...")
            all_entries.extend(parse_file(f))
        return all_entries

    if path.is_file():
        return parse_file(path)

    raise FileNotFoundError(f"Path does not exist: {path}")
