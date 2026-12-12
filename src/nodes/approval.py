from langgraph.types import interrupt

from src.state import TicketState


def approval_gate(state: TicketState) -> dict:
    if not state.get("needs_approval"):
        return {"approval_status": "not_needed"}

    decision = interrupt({
        "ticket_id": state["ticket_id"],
        "message": state["message"],
        "draft": state["draft"],
    })

    if decision == "approve":
        return {"approval_status": "approved"}
    return {"approval_status": "rejected"}