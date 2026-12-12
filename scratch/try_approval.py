from langgraph.types import Command
from src.graph import graph

config = {"configurable": {"thread_id": "T-100"}}
ticket = {
    "ticket_id": "T-100",
    "message": "Please give me my money back, the product arrived broken",
    "order_id": None,
    "retry_count": 0,
}

result = graph.invoke(ticket, config)
print("Paused:", "__interrupt__" in result)
print("Waiting node:", graph.get_state(config).next)
print("Draft waiting for approval:\n", result["draft"])

decision = input("\nApprove this reply? (approve/reject): ")
result = graph.invoke(Command(resume=decision), config)
print("approval_status:", result["approval_status"])
print("final_reply:", result["final_reply"])