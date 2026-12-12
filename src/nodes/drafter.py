from src.state import TicketState
from src.llm import get_llm, message_text

DRAFTER_PROMPT = """You write replies to customer support tickets.

Rules:
- Be polite, short, and clear (under 120 words).
- Address the customer's actual problem.
- Use only facts from the analysis. Never invent amounts, dates, or promises.
- Never say a refund is approved or guaranteed. You may state eligibility facts from the analysis, and say a team member will confirm the next steps.- If reviewer feedback is given, fix those problems.
- You only know what is in the analysis. If it does not contain what the customer needs (a status, a time, a cause, or steps), do not guess. Say that a team member will follow up.
- Never mention opening hours, outages, known issues, or troubleshooting steps unless they appear in the analysis.
- Never say you have forwarded, escalated, or processed anything. Say that a team member will review it and follow up.
- If the analysis contains company information that answers the question, answer using it directly. Add nothing beyond it.
- Never include contact details or placeholders such as [EMAIL], [PHONE] or [CARD] in the reply. The reply is sent to the customer automatically.
"""


def draft_reply(state: TicketState) -> dict:
    text = (
        f"Customer message:\n{state['message']}\n\n"
        f"Analysis:\n{state['analysis']}"
    )
    feedback = state.get("review_feedback", "")
    if feedback:
        text += f"\n\nReviewer feedback to fix:\n{feedback}"

    reply = get_llm().invoke([("system", DRAFTER_PROMPT), ("human", text)])
    return {
        "draft": message_text(reply),
        "retry_count": state.get("retry_count", 0) + 1,
    }
    
