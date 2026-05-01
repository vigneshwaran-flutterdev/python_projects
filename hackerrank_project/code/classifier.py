"""
classifier.py
-------------
Rule-based ticket classifier.
Determines:
  - request_type: FAQ | Bug | Billing | Fraud | Account Access | Permissions
  - product_area: HackerRank | Claude | Visa | Unknown

Priority order for mixed intent (highest → lowest):
  Fraud > Billing > Account Access > Permissions > Bug > FAQ
"""

# ---------------------------------------------------------------------------
# Keyword maps  (all lowercase for case-insensitive matching)
# ---------------------------------------------------------------------------

REQUEST_TYPE_KEYWORDS = {
    "Fraud": [
        "fraud", "fraudulent", "unauthorized", "did not authorize",
        "did not make", "never made", "never purchased", "scam",
        "stolen card", "card stolen", "hacked my", "account takeover",
        "identity theft", "phishing", "unrecognized charge",
        "suspicious transaction", "suspicious login", "someone hacked",
    ],
    "Billing": [
        "charge", "charged", "invoice", "payment", "refund", "overcharged",
        "duplicate charge", "billing", "subscription", "cancel", "cancel my",
        "double charge", "wrong amount", "billed", "transaction dispute",
        "dispute", "chargeback",
    ],
    "Account Access": [
        "log in", "login", "sign in", "cannot access", "locked out",
        "locked", "password", "reset password", "forgot password",
        "account locked", "2fa", "two-factor", "two factor",
        "authentication", "compromised", "lost access", "account hacked",
        "api key", "api keys", "exposed", "revoke",
    ],
    "Permissions": [
        "permission", "permissions", "role", "roles", "team member",
        "team access", "recruiter", "admin", "access rights", "whitelist",
        "whitelisted", "manager", "viewer", "team dashboard",
    ],
    "Bug": [
        "bug", "error", "not loading", "blank screen", "not working",
        "broken", "crash", "fails", "failing", "not showing", "pending",
        "not recorded", "not registering", "wrong output", "incorrect output",
        "code editor", "submission", "test case",
    ],
    "FAQ": [
        "how do i", "how to", "what is", "what are", "which",
        "can i", "do you", "tell me", "information", "help me understand",
        "explain", "languages", "features", "plan", "upgrade", "price",
        "pricing", "support", "contact",
    ],
}

PRODUCT_KEYWORDS = {
    "HackerRank": [
        "hackerrank", "hacker rank", "coding challenge", "coding test",
        "assessment", "leaderboard", "code editor", "test case",
        "recruiter dashboard", "candidate", "proctoring",
    ],
    "Claude": [
        "claude", "anthropic", "claude pro", "claude api", "claude free",
        "claude team", "api key", "console.anthropic", "claude account",
    ],
    "Visa": [
        "visa", "visa card", "card", "transaction", "chargeback",
        "merchant", "card number", "cvv", "issuing bank", "bank",
        "statement", "billing address", "lost card", "debit card",
    ],
}

# Tie-break priority (lower index = higher priority)
TYPE_PRIORITY = ["Fraud", "Billing", "Account Access", "Permissions", "Bug", "FAQ"]


def _text(ticket: dict) -> str:
    """Combine subject + description into one lowercase string."""
    return (ticket.get("subject", "") + " " + ticket.get("issue", "")).lower()


def classify_request_type(ticket: dict) -> str:
    """
    Returns the highest-priority matching request_type.
    Falls back to 'FAQ' if no keywords match.
    """

    text = _text(ticket)
    if len(text.strip())<5:
        return "invalid"
        
    matched_types = set()

    for rtype, keywords in REQUEST_TYPE_KEYWORDS.items():
        if any(kw in text for kw in keywords):
            matched_types.add(rtype)

    # Return the highest-priority match
    for rtype in TYPE_PRIORITY:
        if rtype in matched_types:
            return rtype

    return "FAQ"  # default fallback


def classify_product_area(ticket: dict) -> str:
    """
    Returns the product area based on keyword matching.
    Falls back to 'Unknown' if no product keywords found.
    """
    text = _text(ticket)
    scores = {}

    for product, keywords in PRODUCT_KEYWORDS.items():
        count = sum(1 for kw in keywords if kw in text)
        if count > 0:
            scores[product] = count

    if not scores:
        return "Unknown"

    # Return product with the most keyword hits
    return max(scores, key=scores.get)


def classify(ticket: dict) -> dict:
    """
    Full classification of a single ticket.
    Returns dict with request_type and product_area.
    """
    return {
        "request_type": classify_request_type(ticket),
        "product_area": classify_product_area(ticket),
    }
