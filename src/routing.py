from src.state import TicketState

KNOWN_CATEGORIES = {"billing", "technical", "refund"}


def route_by_category(state: TicketState) -> str:
    category = state.get("category")
    return category if category in KNOWN_CATEGORIES else "other"

MAX_DRAFTS = 3


def route_after_review(state: TicketState) -> str:
    if state.get("review_passed"):
        return "done"
    if state.get("retry_count", 0) >= MAX_DRAFTS:
        return "escalate"
    return "retry"

def route_after_guard(state: TicketState) -> str:
    return "suspicious" if state.get("injection_suspected") else "safe"