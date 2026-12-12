from typing import TypedDict, Literal, Optional

Category = Literal["billing", "technical", "refund", "other"]
Priority = Literal["low", "medium", "high"]
ApprovalStatus = Literal["not_needed", "pending", "approved", "rejected"]

class TicketState(TypedDict):
    # input
    ticket_id: str
    message: str
    order_id: Optional[str]
    injection_suspected: bool

    # classifier output
    category: Category
    priority: Priority

    # specialist output
    analysis: str

    # draft and review loop
    draft: str
    review_passed: bool
    review_feedback: str
    retry_count: int

    # approval
    needs_approval: bool
    approval_status: ApprovalStatus

    # result
    final_reply: str
    
