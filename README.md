# Log Intelligence & Incident Reporting System (LIIRS)

A Python CLI tool that parses raw application log files, transforms them into structured formats, generates incident summary reports, and raises alerts based on configurable thresholds.

---

## Project Structure

```
liirs/
├── main.py              # CLI entry point
├── parser.py            # Log parsing engine (regex)
├── transformer.py       # CSV + JSON transformation
├── reporter.py          # Summary report + alert system
├── logs/
│   └── sample.log       # Sample input log file
├── output/              # Generated at runtime
│   ├── logs.csv
│   ├── logs.json
│   ├── summary_report.json
│   └── alerts.txt
└── README.md
```

---

## Setup Instructions

### Requirements

- Python 3.10 or higher
- No external libraries required — uses Python standard library only

### Check your Python version

```bash
py --version
```

### Clone or download the project

If you have the folder already, just navigate into it:

```bash
cd path/to/liirs
```

---

## How to Run

### Basic usage — process a single log file

```bash
py main.py logs/sample.log
```

This will:
- Parse all log entries from the file
- Output `logs.csv` and `logs.json` to the `output/` folder
- Generate `summary_report.json`
- Generate `alerts.txt` if any thresholds are breached

---

### Optional CLI flags

**Print the summary report to the console:**
```bash
py main.py logs/sample.log --summary
```

**Output CSV only:**
```bash
py main.py logs/sample.log --format csv
```

**Output JSON only:**
```bash
py main.py logs/sample.log --format json
```

**Output both CSV and JSON (default):**
```bash
py main.py logs/sample.log --format both
```

---

### Bonus — process an entire folder of log files

```bash
py main.py logs/
```

The script will find all `.log` and `.txt` files in the folder, combine them, and process everything as one dataset.

---

## Input Log Format

Each line in the log file must follow this format:

```
YYYY-MM-DD HH:MM:SS LEVEL service-name RequestID=<id> ResponseTime=<N>ms <message>
```

**Example entries:**
```
2026-03-28 09:15:02 INFO auth-service RequestID=abc123 ResponseTime=120ms User login successful
2026-03-28 09:15:05 ERROR payment-service RequestID=abc124 ResponseTime=950ms Payment timeout
2026-03-28 09:15:10 WARNING inventory-service RequestID=abc125 ResponseTime=400ms Low stock sync delay
```

Supported log levels: `INFO`, `ERROR`, `WARNING`, `DEBUG`, `CRITICAL`

Lines that do not match this format are skipped with a warning printed to the console.

---

## Output Files

All output files are saved to the `output/` directory. **This folder is created automatically when you run the script — you do not need to create it manually.**

> To start fresh and regenerate all files, delete everything inside `output/` and run the script again.

---

### `logs.csv` — Structured spreadsheet of all log entries

**What it is:** Every log entry from your raw file converted into a clean table with one row per entry. You can open this directly in Excel or Google Sheets to filter, sort, and analyse.

**Command to generate it:**
```bash
py main.py logs/sample.log --format csv
```

**What it looks like:**
| timestamp | service | level | request_id | response_time_ms | message |
|---|---|---|---|---|---|
| 2026-03-28 09:15:02 | auth-service | INFO | abc123 | 120 | User login successful |
| 2026-03-28 09:15:05 | payment-service | ERROR | abc124 | 950 | Payment timeout |

---

### `logs.json` — Same data in JSON format

**What it is:** The exact same log data as `logs.csv` but formatted as a JSON array. Useful when another application, API, or script needs to read and process the log data programmatically.

**Command to generate it:**
```bash
py main.py logs/sample.log --format json
```

**What it looks like:**
```json
[
  {
    "timestamp": "2026-03-28 09:15:02",
    "level": "INFO",
    "service": "auth-service",
    "request_id": "abc123",
    "response_time_ms": 120,
    "message": "User login successful"
  }
]
```

---

### `summary_report.json` — Statistics and analysis of the logs

**What it is:** A high-level breakdown of everything that happened across all log entries — totals, averages, and which service caused the most problems. This is what a team lead or engineer would look at first to understand the health of the system.

**Command to generate it:**
```bash
py main.py logs/sample.log
```
_(Always generated on every run)_

**What it looks like:**
```json
{
  "total_entries": 15,
  "total_errors": 6,
  "total_warnings": 3,
  "average_response_time_ms": 424.0,
  "slowest_request": {
    "request_id": "abc124",
    "service": "payment-service",
    "response_time_ms": 950,
    "timestamp": "2026-03-28 09:15:05"
  },
  "most_error_prone_service": "payment-service",
  "error_count_by_service": {
    "payment-service": 4,
    "inventory-service": 1,
    "auth-service": 1
  }
}
```

To also print this to the console while running:
```bash
py main.py logs/sample.log --summary
```

---

### `alerts.txt` — Red flags that need immediate attention

**What it is:** A list of entries that breached the alert thresholds — any request that was too slow (>800ms) or any service with too many errors (>3). In a real system, this file would trigger a notification to the on-call engineer. If no thresholds are breached, this file is not created.

**Command to generate it:**
```bash
py main.py logs/sample.log
```
_(Automatically generated if any alerts are triggered)_

**What it looks like:**
```
ALERT: payment-service exceeded response time threshold (RequestID=abc124, 950ms > 800ms)
ALERT: payment-service exceeded response time threshold (RequestID=abc127, 870ms > 800ms)
ALERT: payment-service error count (4) exceeded threshold of 3
```

---

### Generate all output files at once

```bash
py main.py logs/sample.log --summary
```

This single command produces all four files and prints the summary to the console.

---

## Alert Thresholds

| Condition | Default Threshold |
|---|---|
| Response time per request | > 800ms |
| Error count per service | > 3 errors |

These constants are defined at the top of `reporter.py` and can be adjusted there.

---

## Assumptions Made

- Each log entry is on a single line in the input file.
- `ResponseTime` is always expressed in milliseconds (e.g., `ResponseTime=120ms`).
- Log level is one of: `INFO`, `ERROR`, `WARNING`, `DEBUG`, `CRITICAL`.
- Lines that don't match the expected format are silently skipped (with a warning printed).
- When processing a folder, only `.log` and `.txt` files are picked up.
- All output is written to the `output/` directory relative to where the script is run.

---

## Libraries Used

| Library | Purpose |
|---|---|
| `re` | Regex-based log line parsing |
| `csv` | Writing structured CSV output |
| `json` | Writing structured JSON output |
| `argparse` | CLI argument parsing |
| `pathlib` | File and directory handling |
| `collections` | Counting errors per service |
