from src.state import TicketState
from src.rag.knowledge_base import search_with_scores
from src.tools.orders import (
    get_order,
    extract_order_id,
    find_duplicate_charges,
    check_refund_eligibility,
)

MIN_SCORE = 0.63         


def _find_order(state: TicketState):
    order_id = state.get("order_id") or extract_order_id(state["message"])
    return order_id, get_order(order_id)


def _missing_order_text(order_id):
    if order_id is None:
        return "No order number was found in the ticket. Ask the customer for their order number."
    return f"Order {order_id} was not found in our system. Ask the customer to check the order number."


def _knowledge_analysis(state: TicketState) -> str:
    results = search_with_scores(state["message"], k=2)
    relevant = [(doc, score) for doc, score in results if score >= MIN_SCORE]

    if not relevant:
        return (
            "No matching company policy or help article was found. "
            "Do not guess. Say that a team member will review the question and follow up."
        )

    lines = ["Relevant company information:"]
    for doc, _ in relevant:
        text = doc.page_content.replace("\n", " ")
        lines.append(f"[{doc.metadata['source']}] {text}")
    return " ".join(lines)


def billing_specialist(state: TicketState) -> dict:
    order_id, order = _find_order(state)

    if order is None:
        analysis = _missing_order_text(order_id)
    else:
        parts = [
            f"Order {order_id}: {order['item']}, total {order['amount']} {order['currency']}, status {order['status']}.",
            f"Number of charges on this order: {len(order['charges'])}.",
        ]
        duplicates = find_duplicate_charges(order)
        if duplicates:
            d = duplicates[0]
            parts.append(
                f"Duplicate charge detected: {d['amount']} {order['currency']} was charged more than once on {d['date']}."
            )
        else:
            parts.append("No duplicate charge was found.")

        if order["status"] == "cancelled" and order["charges"]:
            total = sum(c["amount"] for c in order["charges"])
            parts.append(
                f"PROBLEM: the order is cancelled but {total} {order['currency']} was charged. "
                "The charge may need to be returned to the customer. The billing team must review this."
            )
        analysis = " ".join(parts)

    return {"order_id": order_id, "analysis": analysis, "needs_approval": False}


def refund_specialist(state: TicketState) -> dict:
    order_id, order = _find_order(state)

    if order is None:
        analysis = _missing_order_text(order_id)
    else:
        result = check_refund_eligibility(order)
        verdict = "ELIGIBLE" if result["eligible"] else "NOT ELIGIBLE"
        analysis = (
            f"Order {order_id}: {order['item']}, {order['amount']} {order['currency']}. "
            f"Refund check: {verdict}. {result['reason']}"
        )

    return {"order_id": order_id, "analysis": analysis, "needs_approval": True}


def technical_specialist(state: TicketState) -> dict:
    return {"analysis": _knowledge_analysis(state), "needs_approval": False}


def other_specialist(state: TicketState) -> dict:
    return {"analysis": _knowledge_analysis(state), "needs_approval": False}

