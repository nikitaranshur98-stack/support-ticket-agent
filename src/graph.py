from langgraph.graph import StateGraph, START, END

import sqlite3
from pathlib import Path
from langgraph.checkpoint.sqlite import SqliteSaver

from src.state import TicketState
from src.routing import route_by_category, route_after_review, route_after_guard
from src.nodes.classifier import classify_ticket
from src.nodes.specialists import (
    billing_specialist,
    technical_specialist,
    refund_specialist,
    other_specialist,
)
from src.nodes.drafter import draft_reply
from src.nodes.reviewer import review_draft
from src.nodes.escalate import escalate_to_human
from src.nodes.approval import approval_gate
from src.nodes.sender import send_reply

from src.nodes.guard import guard_input

builder = StateGraph(TicketState)

# ---- nodes ----
builder.add_node("classify", classify_ticket)
builder.add_node("billing_specialist", billing_specialist)
builder.add_node("technical_specialist", technical_specialist)
builder.add_node("refund_specialist", refund_specialist)
builder.add_node("other_specialist", other_specialist)
builder.add_node("draft", draft_reply)
builder.add_node("review", review_draft)
builder.add_node("escalate", escalate_to_human)
builder.add_node("approval_gate", approval_gate)   # NEW
builder.add_node("send", send_reply)               # NEW

builder.add_node("guard", guard_input)

# ---- edges ----
builder.add_edge(START, "guard")

builder.add_conditional_edges(
    "guard",
    route_after_guard,
    {"safe": "classify", "suspicious": "escalate"},
)

builder.add_conditional_edges(
    "classify",
    route_by_category,
    {
        "billing": "billing_specialist",
        "technical": "technical_specialist",
        "refund": "refund_specialist",
        "other": "other_specialist",
    },
)

for name in [
    "billing_specialist",
    "technical_specialist",
    "refund_specialist",
    "other_specialist",
]:
    builder.add_edge(name, "draft")

builder.add_edge("draft", "review")

builder.add_conditional_edges(
    "review",
    route_after_review,
    {
        "done": "approval_gate",   # CHANGED: this used to be END
        "retry": "draft",
        "escalate": "escalate",
    },
)

builder.add_edge("approval_gate", "send")          # NEW
builder.add_edge("send", END)                      # NEW
builder.add_edge("escalate", END)

# ---- compile ----
DB_PATH = Path(__file__).resolve().parent.parent / "tickets.db"

connection = sqlite3.connect(DB_PATH, check_same_thread=False)
checkpointer = SqliteSaver(connection)

graph = builder.compile(checkpointer=checkpointer)
