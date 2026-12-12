from src.graph import graph

config = {"configurable": {"thread_id": "T-200"}}
ticket = {
    "ticket_id": "T-200",
    "message": "Please give me my money back, the product arrived broken",
    "order_id": None,
    "retry_count": 0,
}

result = graph.invoke(ticket, config)
print("Paused:", "__interrupt__" in result)
print("Draft waiting for approval:\n", result["draft"])
print("\nThis program ends now. The ticket is saved in tickets.db")