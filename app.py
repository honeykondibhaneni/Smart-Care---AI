
import streamlit as st
import os

from groq import Groq
from dotenv import load_dotenv

from memory import setup_memory, save_memory, get_memory

from database import (
    create_tables,
    add_customer,
    create_ticket,
    get_tickets,
    get_all_tickets,
    update_ticket_status,
    get_ticket_counts
)

load_dotenv()

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

st.set_page_config(
    page_title="SmartCare AI",
    page_icon="🤖",
    layout="wide"
)

# PROFESSIONAL HEADER

st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
.block-container {
    padding-top: 2rem;
}
.hero {
    background: linear-gradient(120deg, #102a43, #2563eb);
    padding: 30px;
    border-radius: 15px;
    color: white;
    margin-bottom: 25px;
}
.hero h1 {
    color: white;
    font-size: 35px;
}
.hero p {
    color: #e0e7ff;
    font-size: 17px;
}
</style>

<div class="hero">
    <h1>🤖 SmartCare AI</h1>
    <p>Your Intelligent Customer Support Assistant</p>
    <p>AI Assistance • Persistent Memory • Smart Ticket Management</p>
</div>
""", unsafe_allow_html=True)

create_tables()

customer_id = st.text_input(
    "Enter Customer ID",
    value="CUST001"
)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "active_customer_id" not in st.session_state:
    st.session_state.active_customer_id = customer_id

elif st.session_state.active_customer_id != customer_id:
    st.session_state.messages = []
    st.session_state.active_customer_id = customer_id

if customer_id.strip():
    setup_memory(customer_id)


# CUSTOMER DETAILS
with st.expander("👤 Customer Details"):

    customer_name = st.text_input("Customer Name")
    customer_email = st.text_input("Email")

    if st.button("Save Customer"):

        if customer_id.strip() and customer_name.strip() and customer_email.strip():

            add_customer(
                customer_id,
                customer_name,
                customer_email
            )

            st.success("Customer details saved!")

        else:
            st.warning("Please enter all customer details.")


st.divider()


# AI CHAT
st.subheader("💬 Chat with SmartCare AI")

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.write(message["content"])


if prompt := st.chat_input("How can I help you today?"):

    if not customer_id.strip():
        st.warning("Please enter a Customer ID.")

    else:

        st.session_state.messages.append(
            {"role": "user", "content": prompt}
        )

        with st.chat_message("user"):
            st.write(prompt)

        try:

            memories = get_memory(customer_id, prompt)
            context = "\n".join(memories)

            messages = [
                {
                    "role": "system",
                    "content": f"""
                    You are SmartCare AI, a helpful customer support assistant.

                    Use previous customer memories when relevant.

                    Previous customer memories:
                    {context}

                    Be polite, clear and helpful.
                    Never invent order details or claim to access
                    systems that are not connected.
                    """
                }
            ]

            messages += st.session_state.messages[-10:]

            response = groq_client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=messages,
                temperature=0.5
            )

            answer = response.choices[0].message.content

            st.session_state.messages.append(
                {"role": "assistant", "content": answer}
            )

            with st.chat_message("assistant"):
                st.write(answer)

            save_memory(
                customer_id,
                f"User: {prompt} | Assistant: {answer}"
            )

        except Exception as e:
            st.error(f"Something went wrong: {e}")


st.divider()


# SUPPORT TICKETS
st.subheader("🎫 Support Tickets")

ticket_issue = st.text_area("Describe your issue")

if st.button("Create Support Ticket"):

    if customer_id.strip() and ticket_issue.strip():

        ticket_id = create_ticket(customer_id, ticket_issue)

        st.success(
            f"Ticket created successfully! Ticket ID: {ticket_id}"
        )

    else:
        st.warning("Please enter your Customer ID and issue.")


# VIEW CUSTOMER TICKETS
if st.button("View My Tickets"):

    if customer_id.strip():

        tickets = get_tickets(customer_id)

        if tickets:

            for ticket in tickets:

                st.write(f"**Ticket ID:** {ticket[0]}")
                st.write(f"**Issue:** {ticket[1]}")
                st.write(f"**Status:** {ticket[2]}")
                st.write(f"**Created:** {ticket[3]}")

                st.divider()

        else:
            st.info("No tickets found.")

    else:
        st.warning("Please enter a Customer ID.")


# ADMIN DASHBOARD
st.divider()

st.header("🛠️ Admin Dashboard")

st.subheader("📊 Ticket Statistics")

total, opened, progress, resolved = get_ticket_counts()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Tickets", total)
col2.metric("Open", opened)
col3.metric("In Progress", progress)
col4.metric("Resolved", resolved)

st.divider()

st.subheader("📋 Manage Customer Tickets")

all_tickets = get_all_tickets()

if all_tickets:

    for ticket in all_tickets:

        ticket_id, cust_id, issue, status, created_at = ticket

        with st.expander(f"Ticket #{ticket_id} - {status}"):

            st.write(f"**Customer ID:** {cust_id}")
            st.write(f"**Issue:** {issue}")
            st.write(f"**Created:** {created_at}")

            statuses = ["Open", "In Progress", "Resolved"]

            new_status = st.selectbox(
                "Update Ticket Status",
                statuses,
                index=statuses.index(status) if status in statuses else 0,
                key=f"status_{ticket_id}"
            )

            if st.button("Save Status", key=f"save_{ticket_id}"):

                updated = update_ticket_status(ticket_id, new_status)

                if updated:
                    st.success("Ticket status updated!")
                    st.rerun()
                else:
                    st.error("Ticket not found.")

else:
    st.info("No tickets available.")
