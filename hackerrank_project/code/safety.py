"""
safety.py
---------
Determines whether a ticket should be ANSWERED or ESCALATED.

Escalation triggers:
  1. Request type is Fraud        → always escalate
  2. Request type is Billing      → always escalate (disputes need human review)
  3. Request type is Account Access + security keywords → escalate
  4. Product area is Unknown      → escalate (no corpus to retrieve from)
  5. Retrieval similarity score is below threshold → escalate
  6. No relevant documents found  → escalate
"""

# Similarity score below this threshold → escalate
SIMILARITY_THRESHOLD = 0.10

# Request types that always trigger escalation
ALWAYS_ESCALATE_TYPES = {"Fraud", "Billing"}

# Keywords that, combined with Account Access, indicate a security incident
SECURITY_KEYWORDS = [
    "hacked", "compromised", "unauthorized", "suspicious login",
    "account takeover", "someone else", "breach", "exposed", "stolen",
    "not me", "did not do this", "i did not", "never made",
]


def _contains_security_signal(ticket: dict) -> bool:
    """Check if ticket text contains security-related keywords."""
    text = (ticket.get("subject", "") + " " + ticket.get("description", "")).lower()
    return any(kw in text for kw in SECURITY_KEYWORDS)


def evaluate(ticket: dict, classification: dict, similarity_score: float, num_chunks: int) -> dict:
    """
    Evaluates risk and returns escalation decision.

    Parameters:
        ticket         : raw ticket dict (subject + description)
        classification : output of classifier.classify()
        similarity_score : top cosine similarity score from retriever
        num_chunks       : number of relevant chunks retrieved

    Returns:
        dict with keys:
            decision  : "ANSWER" or "ESCALATE"
            reason    : human-readable explanation
    """
    request_type = classification.get("request_type", "FAQ")
    product_area = classification.get("product_area", "Unknown")

    # Rule 1: Fraud → always escalate
    if request_type == "Fraud":
        return {
            "decision": "ESCALATE",
            "reason": "Fraud or unauthorized transaction detected. Requires immediate human review.",
        }

    # Rule 2: Billing dispute → always escalate
    if request_type == "Billing":
        return {
            "decision": "ESCALATE",
            "reason": "Billing dispute or payment issue requires human review by billing team.",
        }

    # Rule 3: Account Access + security signal → escalate
    if request_type == "Account Access" and _contains_security_signal(ticket):
        return {
            "decision": "ESCALATE",
            "reason": "Potential security incident or account compromise detected. Requires security team review.",
        }

    # Rule 4: Unknown product → cannot retrieve, escalate
    if product_area == "Unknown":
        return {
            "decision": "ESCALATE",
            "reason": "Product area could not be identified. No corpus available for this query.",
        }

    # Rule 5: No relevant chunks found
    if num_chunks == 0:
        return {
            "decision": "ESCALATE",
            "reason": "No relevant documentation found in support corpus.",
        }

    # Rule 6: Low similarity score → low confidence, escalate
    if similarity_score < SIMILARITY_THRESHOLD:
        return {
            "decision": "ESCALATE",
            "reason": f"Low retrieval confidence (score={similarity_score:.3f}). Cannot reliably answer from corpus.",
        }

    # All checks passed → safe to answer
    return {
        "decision": "ANSWER",
        "reason": f"Sufficient documentation found (score={similarity_score:.3f}).",
    }
