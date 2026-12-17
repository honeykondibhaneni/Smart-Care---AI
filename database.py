
import sqlite3
from datetime import datetime


DB_NAME = "smartcare.db"


# Database connection
def connect_db():
    conn = sqlite3.connect(DB_NAME)
    return conn


# Create database tables
def create_tables():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id TEXT PRIMARY KEY,
            customer_name TEXT NOT NULL,
            customer_email TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT NOT NULL,
            issue TEXT NOT NULL,
            status TEXT DEFAULT 'Open',
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Add customer
def add_customer(customer_id, customer_name, customer_email):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO customers
        (customer_id, customer_name, customer_email)
        VALUES (?, ?, ?)
    """, (customer_id, customer_name, customer_email))

    conn.commit()
    conn.close()


# Create support ticket
def create_ticket(customer_id, issue):

    conn = connect_db()
    cursor = conn.cursor()

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT INTO tickets
        (customer_id, issue, status, created_at)
        VALUES (?, ?, ?, ?)
    """, (customer_id, issue, "Open", created_at))

    ticket_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return ticket_id


# Get tickets for one customer
def get_tickets(customer_id):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT ticket_id, issue, status, created_at
        FROM tickets
        WHERE customer_id = ?
        ORDER BY created_at DESC
    """, (customer_id,))

    tickets = cursor.fetchall()

    conn.close()

    return tickets


# Get all customer tickets
def get_all_tickets():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT ticket_id, customer_id, issue, status, created_at
        FROM tickets
        ORDER BY created_at DESC
    """)

    tickets = cursor.fetchall()

    conn.close()

    return tickets


# Update ticket status
def update_ticket_status(ticket_id, new_status):

    allowed_statuses = ["Open", "In Progress", "Resolved"]

    if new_status not in allowed_statuses:
        raise ValueError("Invalid ticket status")

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE tickets
        SET status = ?
        WHERE ticket_id = ?
    """, (new_status, ticket_id))

    updated = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return updated


# Get total ticket count
def get_ticket_counts():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COUNT(*),
            SUM(CASE WHEN status = 'Open' THEN 1 ELSE 0 END),
            SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END),
            SUM(CASE WHEN status = 'Resolved' THEN 1 ELSE 0 END)
        FROM tickets
    """)

    result = cursor.fetchone()

    conn.close()

    return tuple(value or 0 for value in result)
