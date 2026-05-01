"""
main.py
-------
Support Triage Agent — Entry Point

Pipeline:
  1. Load tickets from support_issues/support_issues.csv
  2. Build TF-IDF retrieval index from data/ corpus
  3. For each ticket:
       a. Classify (request_type + product_area)
       b. Retrieve relevant documentation chunks
       c. Evaluate safety / escalation risk
       d. Generate response
  4. Write output.csv and log.txt

Run from project root:
    python main.py
"""

import sys
import os

# Allow importing from code/ when run from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "code"))

from classifier import classify
from retriever import Retriever
from safety import evaluate
from responder import generate_response
from utils import load_tickets, write_output_csv, write_log, build_query_text

# ---------------------------------------------------------------------------
# Path configuration (relative to project root)
# ---------------------------------------------------------------------------
BASE_DIR      = os.path.dirname(os.path.abspath(__file__))
DATA_DIR      = os.path.join(BASE_DIR, "data")
TICKETS_PATH  = os.path.join(BASE_DIR, "support_issues", "support_issues.csv")
OUTPUT_CSV    = os.path.join(BASE_DIR, "output.csv")
LOG_FILE      = os.path.join(BASE_DIR, "log.txt")


def process_ticket(ticket: dict, retriever: Retriever) -> tuple[dict, dict]:
    """
    Runs the full triage pipeline for a single ticket.

    Returns:
        result_row  : dict for output CSV
        log_entry   : dict for log.txt
    """
    ticket_id = ticket.get("ticket_id", "UNKNOWN")
    query_text = build_query_text(ticket)

    # --- Step 1: Classify ---
    classification = classify(ticket)
    if ticket.get("company"):
        product_area = ticket["company"]

    request_type = classification["request_type"]
    product_area = classification["product_area"]

    # --- Step 2: Retrieve relevant documentation ---
    chunks = retriever.query(query_text, product_area=product_area)
    similarity_score = chunks[0]["score"] if chunks else 0.0
    num_chunks = len(chunks)
    sources = list({c["source"] for c in chunks})

    # --- Step 3: Safety evaluation ---
    safety_result = evaluate(ticket, classification, similarity_score, num_chunks)
    decision = safety_result["decision"]
    reason   = safety_result["reason"]

    # --- Step 4: Generate response ---
    response = generate_response(decision, chunks)

    # --- Assemble output row ---
    def map_request_type(rtype):
        if rtype == "Bug":
            return "bug"
        if rtype in ["Fraud", "Billing", "Account Access"]:
            return "product_issue"
        if rtype == "FAQ":
            return "feature_request"
        return "invalid"


    status = "replied" if decision == "ANSWER" else "escalated"

    result_row = {
        "status": status,
        "product_area": product_area,
        "response": response,
        "justification": reason,
        "request_type": map_request_type(request_type),
    }

    # --- Assemble log entry ---
    log_entry = {
        "ticket_id":        ticket_id,
        "subject":          ticket.get("subject", ""),
        "request_type":     request_type,
        "product_area":     product_area,
        "decision":         decision,
        "reason":           reason,
        "similarity_score": similarity_score,
        "num_chunks":       num_chunks,
        "sources":          sources,
    }

    return result_row, log_entry


def main():
    print("\n" + "=" * 60)
    print("  Support Triage Agent — Starting")
    print("=" * 60 + "\n")

    # --- Load tickets ---
    tickets = load_tickets(TICKETS_PATH)

    # --- Build retrieval index ---
    print(f"[...] Building TF-IDF index from {DATA_DIR} ...")
    retriever = Retriever(DATA_DIR)
    print(f"[✓] Index built — {len(retriever.chunks)} chunks indexed\n")

    # --- Process each ticket ---
    results   = []
    log_entries = []

    for ticket in tickets:
        result_row, log_entry = process_ticket(ticket, retriever)
        results.append(result_row)
        log_entries.append(log_entry)

        # Console progress
        icon = "⚠️  ESCALATE" if result_row["status"] == "escalated" else "✅ ANSWER"
        print(
            f"{result_row['request_type']:14s} | "
            f"{result_row['product_area']:12s} | "
            f"{icon}"
        )

    # --- Write outputs ---
    print()
    write_output_csv(results, OUTPUT_CSV)
    write_log(log_entries, LOG_FILE)

    # --- Summary ---
    answered  = sum(1 for r in results if r["status"] == "replied")
    escalated = sum(1 for r in results if r["status"] == "escalated")

    print(f"\n{'=' * 60}")
    print(f"  Processing Complete")
    print(f"  Total Tickets : {len(results)}")
    print(f"  Answered      : {answered}")
    print(f"  Escalated     : {escalated}")
    print(f"{'=' * 60}\n")


if __name__ == "__main__":
    main()
