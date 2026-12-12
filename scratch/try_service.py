from src.tickets import submit_ticket, list_tickets, decide

out = submit_ticket("My order arrived broken, I want a refund")
print("Submitted:", out["ticket_id"], "| paused:", out["paused"])

waiting = [t for t in list_tickets() if t["status"] == "waiting"]
print("Waiting for approval:", [t["ticket_id"] for t in waiting])

decide(out["ticket_id"], "approve")

for t in list_tickets():
    print(t["ticket_id"], t["status"], t["approval_status"])