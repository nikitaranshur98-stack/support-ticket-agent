from src.state import TicketState
ticket: TicketState = {
    "ticket_id": "T-001",
    "message": "I was charged twice for order 1042",
    "order_id": "1042",
    "category": "billing",
    "priority": "high",
    "analysis": "",
    "draft": "",
    "review_passed": False,
    "review_feedback": "",
    "retry_count": 0,
    "needs_approval": False,
    "approval_status": "not_needed",
    "final_reply": "",
}

def test_ticket_state_can_be_created():
    ticket: TicketState = {
        # ...same fields as before...
    }
    assert ticket["category"] == "billing"
    assert ticket["retry_count"] == 0
from src.state import TicketState


def test_ticket_state_can_be_created():
    ticket: TicketState = {
        "ticket_id": "T-001",
        "message": "I was charged twice for order 1042",
        "order_id": "1042",
        "category": "billing",
        "priority": "high",
        "analysis": "",
        "draft": "",
        "review_passed": False,
        "review_feedback": "",
        "retry_count": 0,
        "needs_approval": False,
        "approval_status": "not_needed",
        "final_reply": "",
    }

    assert ticket["category"] == "billing"
    assert ticket["retry_count"] == 0