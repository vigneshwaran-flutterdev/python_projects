"""
utils.py
--------
Helper utilities for:
  - Writing output CSV (results)
  - Writing log.txt (detailed per-ticket trace)
  - Formatting log entries
"""

import csv
import os
from datetime import datetime

# Output CSV columns (in order)
OUTPUT_COLUMNS = [
    "status",
    "product_area",
    "response",
    "justification",
    "request_type"
]


def write_output_csv(results: list[dict], output_path: str):
    """
    Writes the processed results to output.csv.

    Parameters:
        results     : list of result dicts (one per ticket)
        output_path : file path for output CSV
    """
    # Ensure parent directory exists
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=OUTPUT_COLUMNS, extrasaction="ignore")
        writer.writeheader()
        for row in results:
            writer.writerow({col: row.get(col, "") for col in OUTPUT_COLUMNS})

    print(f"[✓] Output CSV written → {output_path}  ({len(results)} tickets)")


def write_log(log_entries: list[dict], log_path: str):
    """
    Writes detailed processing log to log.txt.

    Parameters:
        log_entries : list of log dicts (one per ticket)
        log_path    : file path for log file
    """
    os.makedirs(os.path.dirname(log_path) or ".", exist_ok=True)

    with open(log_path, "w", encoding="utf-8") as f:
        f.write(f"Support Triage Agent - Processing Log\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 70 + "\n\n")

        for entry in log_entries:
            f.write(f"Ticket ID    : {entry.get('ticket_id', 'N/A')}\n")
            f.write(f"Subject      : {entry.get('subject', 'N/A')}\n")
            f.write(f"Request Type : {entry.get('request_type', 'N/A')}\n")
            f.write(f"Product Area : {entry.get('product_area', 'N/A')}\n")
            f.write(f"Decision     : {entry.get('decision', 'N/A')}\n")
            f.write(f"Sim Score    : {entry.get('similarity_score', 0.0):.4f}\n")
            f.write(f"Chunks Found : {entry.get('num_chunks', 0)}\n")

            reason = entry.get("reason", "")
            if reason:
                f.write(f"Reason       : {reason}\n")

            sources = entry.get("sources", [])
            if sources:
                f.write(f"Sources      : {', '.join(sources)}\n")

            f.write("-" * 70 + "\n\n")

    print(f"[✓] Log file written    → {log_path}  ({len(log_entries)} entries)")


def load_tickets(csv_path: str) -> list[dict]:
    """
    Loads support tickets from CSV file.
    Returns list of dicts with keys: ticket_id, subject, description.
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Support tickets file not found: {csv_path}")

    tickets = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            tickets.append(dict(row))

    print(f"[✓] Loaded {len(tickets)} tickets from {csv_path}")
    return tickets


def build_query_text(ticket: dict) -> str:
    """Combines subject and description for retrieval query."""
    return (ticket.get("subject", "") + " " + ticket.get("description", "")).strip()
