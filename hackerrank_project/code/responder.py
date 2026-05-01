"""
responder.py
------------
Generates safe, grounded responses from retrieved documentation.

Rules:
  - ONLY use content from retrieved chunks (no hallucination)
  - ESCALATE responses are always a fixed safe message
  - ANSWER responses concatenate top retrieved chunks
  - Deduplicates repeated sentences across chunks
"""

# Fixed escalation message (no corpus content used)
ESCALATION_RESPONSE = (
    "This issue cannot be safely resolved using automated support. "
    "Please contact the support team for further assistance."
)

# Suffix appended to all ANSWER responses
ANSWER_SUFFIX = "\n\nIf the issue persists, please contact our support team."


def _deduplicate_sentences(text: str) -> str:
    """Remove duplicate sentences from combined chunk text."""
    seen = set()
    result = []
    for sentence in text.split(". "):
        normalized = sentence.strip().lower()
        if normalized and normalized not in seen:
            seen.add(normalized)
            result.append(sentence.strip())
    return ". ".join(result)


def generate_response(decision: str, retrieved_chunks: list[dict]) -> str:
    """
    Generates the final response string.

    Parameters:
        decision         : "ANSWER" or "ESCALATE"
        retrieved_chunks : list of chunk dicts from retriever.query()

    Returns:
        str: formatted response
    """
    if decision == "ESCALATE" or not retrieved_chunks:
        return ESCALATION_RESPONSE

    # Combine text from all retrieved chunks
    combined = " ".join(chunk["text"] for chunk in retrieved_chunks)
    deduplicated = _deduplicate_sentences(combined)

    # Trim to a reasonable length (avoid overly long responses)
    if len(deduplicated) > 800:
        deduplicated = deduplicated[:797] + "..."

    response = (
        "Based on our support documentation:\n\n"
        f"{deduplicated}"
        f"{ANSWER_SUFFIX}"
    )

    return response
