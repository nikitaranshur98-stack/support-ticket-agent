from src.state import TicketState


def send_reply(state: TicketState) -> dict:
    if state.get("approval_status") == "rejected":
        return {"final_reply": "NOT SENT: rejected by a human reviewer."}
    return {"final_reply": state["draft"]}