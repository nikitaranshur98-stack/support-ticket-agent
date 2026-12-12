from src.tickets import submit_ticket

tickets = [
    "What are your opening hours?",
    "I can't log in, how do I reset my password?",
    "My app keeps crashing on my phone",
    "How long will delivery take?",
    "Can you recommend a good pizza place?",
    "I was charged but my order 1046 was cancelled",
]

for t in tickets:
    out = submit_ticket(t)
    r = out["result"]
    print(t)
    print("  category:", r["category"], "| paused:", out["paused"], "| drafts:", r["retry_count"])
    print("  analysis:", r["analysis"][:200])
    print("  reply:", r.get("final_reply") or r.get("draft", ""))
    print()