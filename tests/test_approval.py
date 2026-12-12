from src.nodes.approval import approval_gate
from src.nodes.sender import send_reply


def test_gate_skips_when_no_approval_needed():
    assert approval_gate({"needs_approval": False}) == {"approval_status": "not_needed"}


def test_sender_sends_the_draft():
    state = {"draft": "Hello", "approval_status": "approved"}
    assert send_reply(state) == {"final_reply": "Hello"}


def test_sender_blocks_rejected_reply():
    state = {"draft": "Hello", "approval_status": "rejected"}
    assert "NOT SENT" in send_reply(state)["final_reply"]