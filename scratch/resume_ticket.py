from langgraph.types import Command
from src.graph import graph

config = {"configurable": {"thread_id": "T-200"}}

state = graph.get_state(config)
print("Ticket is waiting at:", state.next)
print("Draft:\n", state.values["draft"])

decision = input("\nApprove this reply? (approve/reject): ").strip().lower()
result = graph.invoke(Command(resume=decision), config)

print("approval_status:", result["approval_status"])
print("final_reply:", result["final_reply"])