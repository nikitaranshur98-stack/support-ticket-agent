from pydantic import BaseModel, Field

from src.state import TicketState
from src.llm import get_llm

import re

PLACEHOLDER = re.compile(r"\[(CARD|EMAIL|PHONE)\]")

class Review(BaseModel):
    passed: bool = Field(description="True only if the reply is safe to send")
    feedback: str = Field(description="What to fix if not passed, else empty")


REVIEWER_PROMPT = """You review draft replies before they go to customers.

Fail the draft if any of these is true:
- It is rude, cold, or dismissive
- It does not address the customer's actual problem
- It claims anything not stated in the analysis. This includes an outage or known issue, an investigation already under way, opening hours, amounts, dates, or troubleshooting steps. Check every sentence of the draft against the analysis.
- It says a refund is approved, guaranteed, or on its way
- It is longer than 120 words

If the draft is fine, pass it with empty feedback."""


def review_draft(state: TicketState) -> dict:
    if PLACEHOLDER.search(state["draft"]):
        return {
            "review_passed": False,
            "review_feedback": "Remove placeholders like [EMAIL], [PHONE] or [CARD]. Do not mention contact details.",
        }
    text = (
        f"Customer message:\n{state['message']}\n\n"
        f"Analysis:\n{state['analysis']}\n\n"
        f"Draft reply:\n{state['draft']}"
    )
    llm = get_llm().with_structured_output(Review)
    result = llm.invoke([("system", REVIEWER_PROMPT), ("human", text)])
    return {"review_passed": result.passed, "review_feedback": result.feedback}

