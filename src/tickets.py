import uuid

from langgraph.types import Command

from src.graph import graph, checkpointer

from src.nodes.guard import mask_pii

def _config(ticket_id: str) -> dict:
    return {"configurable": {"thread_id": ticket_id}}


def submit_ticket(message: str, order_id: str | None = None) -> dict:
    """Run a new ticket through the graph. Returns early if it pauses for approval."""
    ticket_id = f"T-{uuid.uuid4().hex[:8]}"
    config = {
        **_config(ticket_id),
        "run_name": f"ticket {ticket_id}",
        "tags": ["support-ticket"],
        "metadata": {"ticket_id": ticket_id},
    }
    result = graph.invoke(
        {
            "ticket_id": ticket_id,
            "message": mask_pii(message),
            "order_id": order_id,
            "retry_count": 0,
        },
        config,
    )
    return {
        "ticket_id": ticket_id,
        "paused": "__interrupt__" in result,
        "result": result,
    }


def _all_ticket_ids() -> list[str]:
    ids = []
    for item in checkpointer.list(None):
        ticket_id = item.config["configurable"]["thread_id"]
        if ticket_id not in ids:
            ids.append(ticket_id)
    return ids


def list_tickets() -> list[dict]:
    """Every saved ticket with a simple status: 'waiting' or 'done'."""
    tickets = []
    for ticket_id in _all_ticket_ids():
        state = graph.get_state(_config(ticket_id))
        values = state.values
        tickets.append(
            {
                "ticket_id": ticket_id,
                "status": "waiting" if state.next == ("approval_gate",) else "done",
                "message": values.get("message", ""),
                "category": values.get("category", ""),
                "draft": values.get("draft", ""),
                "approval_status": values.get("approval_status", ""),
                "final_reply": values.get("final_reply", ""),
            }
        )
    return tickets


def decide(ticket_id: str, decision: str) -> dict:
    """Resume a waiting ticket with 'approve' or 'reject'."""
    if decision not in ("approve", "reject"):
        raise ValueError("decision must be 'approve' or 'reject'")
    return graph.invoke(Command(resume=decision), _config(ticket_id))
