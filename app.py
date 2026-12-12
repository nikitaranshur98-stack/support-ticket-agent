import streamlit as st

from src.tickets import submit_ticket, list_tickets, decide

st.set_page_config(page_title="Support Ticket Agent", layout="wide")
st.title("Support Ticket Agent")

tab_new, tab_inbox, tab_all = st.tabs(["New ticket", "Approval inbox", "All tickets"])

# ---------- New ticket ----------
with tab_new:
    message = st.text_area("Customer message", height=120)
    if st.button("Submit ticket"):
        if not message.strip():
            st.error("Please type a message first.")
        else:
            with st.spinner("The agent is working..."):
                out = submit_ticket(message.strip())
            st.success(f"Ticket {out['ticket_id']} processed.")
            if out["paused"]:
                st.warning("This ticket needs human approval. See the Approval inbox tab.")
            else:
                st.write(out["result"].get("final_reply", ""))

# ---------- Approval inbox ----------
with tab_inbox:
    waiting = [t for t in list_tickets() if t["status"] == "waiting"]
    if not waiting:
        st.write("No tickets are waiting for approval.")
    for t in waiting:
        with st.container(border=True):
            st.subheader(t["ticket_id"])
            st.caption(f"Category: {t['category']}")
            st.markdown("**Customer wrote:**")
            st.write(t["message"])
            st.markdown("**Draft reply:**")
            st.write(t["draft"])
            col_approve, col_reject = st.columns(2)
            if col_approve.button("Approve", key=f"approve_{t['ticket_id']}"):
                decide(t["ticket_id"], "approve")
                st.rerun()
            if col_reject.button("Reject", key=f"reject_{t['ticket_id']}"):
                decide(t["ticket_id"], "reject")
                st.rerun()

# ---------- All tickets ----------
with tab_all:
    rows = [
        {
            "Ticket": t["ticket_id"],
            "Status": t["status"],
            "Category": t["category"],
            "Approval": t["approval_status"],
            "Customer message": t["message"],
        }
        for t in list_tickets()
    ]
    if rows:
        st.dataframe(rows, use_container_width=True)
    else:
        st.write("No tickets yet.")