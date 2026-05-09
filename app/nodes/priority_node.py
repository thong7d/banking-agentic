from app.core.schemas import PriorityResult

# --- Keyword sets for rule-based classification ---

HIGH_INTENT_KEYWORDS = {
    "stolen", "unauthorized", "blocked", "fraud", "disputed_charge",
    "compromised", "hack", "scam"
}

HIGH_MESSAGE_KEYWORDS = {
    "urgent", "stolen", "hack", "unauthorized", "fraud", "scam",
    "compromised", "emergency", "immediately", "charged twice", "dispute"
}

MEDIUM_INTENT_KEYWORDS = {
    "transfer_failure", "failed_transfer", "refund_not_showing_up",
    "card_arrival", "request_refund", "card_cancellation",
    "payment_failed", "direct_debit_payment_not_received"
}

MEDIUM_MESSAGE_KEYWORDS = {
    "waiting", "delayed", "not received", "failed", "still waiting",
    "not showing", "haven't received", "not working"
}

LOW_INTENT_KEYWORDS = {
    "exchange_rate", "balance", "supported_cards_and_currencies",
    "change_pin", "card_about_to_expire", "fiat_currency_support",
    "top_up_limits", "atm_support"
}


def _classify(intent: str, message: str) -> tuple[str, str]:
    """Core logic: returns (level, reason)."""
    intent_lower = intent.lower()
    message_lower = message.lower()

    # --- HIGH priority ---
    for kw in HIGH_INTENT_KEYWORDS:
        if kw in intent_lower:
            return "high", f"Intent '{intent}' involves potential fraud, theft, or account security risk."

    for kw in HIGH_MESSAGE_KEYWORDS:
        if kw in message_lower:
            return "high", f"Customer message contains high-urgency keyword: '{kw}'."

    # --- MEDIUM priority ---
    for kw in MEDIUM_INTENT_KEYWORDS:
        if kw in intent_lower:
            return "medium", f"Intent '{intent}' involves a transactional failure or pending issue."

    for kw in MEDIUM_MESSAGE_KEYWORDS:
        if kw in message_lower:
            return "medium", f"Customer message indicates a delay or failure: '{kw}'."

    # --- LOW priority (informational) ---
    for kw in LOW_INTENT_KEYWORDS:
        if kw in intent_lower:
            return "low", f"Intent '{intent}' is an informational query with no immediate risk."

    # Default fallback
    return "low", "No high-urgency signals detected; defaulting to low priority."


async def run(intent: str, message: str) -> PriorityResult:
    """
    Node 2: Priority Classification
    Applies rule-based keyword matching on intent and customer message
    to assign a priority level (high / medium / low).
    """
    level, reason = _classify(intent, message)
    return PriorityResult(level=level, reason=reason)
