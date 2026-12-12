from src.state import TicketState


def escalate_to_human(state: TicketState) -> dict:
    if state.get("injection_suspected"):
        reason = "The ticket contains instructions aimed at the AI system."
    else:
        reason = "No safe draft was produced."
    return {"final_reply": f"ESCALATED: {reason} A human agent must handle this ticket."}


