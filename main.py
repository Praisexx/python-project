"""
main.py - CLI entry point for the Log Intelligence & Incident Reporting System (LIIRS).

Usage:
    python main.py logs.txt
    python main.py logs.txt --format csv
    python main.py logs.txt --format json
    python main.py logs.txt --summary
    python main.py ./logs/
"""

import argparse
import sys
from pathlib import Path

from parser import parse_input
from transformer import transform
from reporter import build_summary, write_summary, print_summary, build_alerts, write_alerts


OUTPUT_DIR = Path('output')


def parse_args():
    parser = argparse.ArgumentParser(
        prog='liirs',
        description='Log Intelligence & Incident Reporting System — parse logs, generate reports and alerts.',
    )
    parser.add_argument(
        'input',
        help='Path to a log file (.txt / .log) or a directory containing log files.',
    )
    parser.add_argument(
        '--format',
        choices=['csv', 'json', 'both'],
        default='both',
        help="Output format for transformed logs (default: both).",
    )
    parser.add_argument(
        '--summary',
        action='store_true',
        help='Print the incident summary report to the console.',
    )
    return parser.parse_args()


def main():
    args = parse_args()
    input_path = Path(args.input)

    print(f"\nLIIRS — Log Intelligence & Incident Reporting System")
    print(f"{'=' * 52}")

    # 1. Parse
    print(f"\n[1/3] Parsing logs from: {input_path}")
    try:
        entries = parse_input(input_path)
    except (FileNotFoundError, ValueError, PermissionError) as e:
        print(f"\nERROR: {e}", file=sys.stderr)
        sys.exit(1)

    if not entries:
        print("  No valid log entries found. Exiting.")
        sys.exit(0)

    print(f"  Parsed {len(entries)} log entries.")

    # 2. Transform
    print(f"\n[2/3] Transforming logs (format: {args.format})")
    try:
        transform(entries, OUTPUT_DIR, fmt=args.format)
    except Exception as e:
        print(f"\nERROR during transformation: {e}", file=sys.stderr)
        sys.exit(1)

    # 3. Report + Alerts
    print(f"\n[3/3] Generating summary report and alerts")
    summary = build_summary(entries)
    write_summary(summary, OUTPUT_DIR)
    alerts = build_alerts(entries)
    write_alerts(alerts, OUTPUT_DIR)

    if args.summary:
        print_summary(summary)

    print(f"\nDone. All output files are in: {OUTPUT_DIR.resolve()}\n")


if __name__ == '__main__':
    main()
