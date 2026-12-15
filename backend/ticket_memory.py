
import json

from database import get_connection
from memory import retain_memory
from memory import MemoryError as HindsightMemoryError


# Retrieve customer-specific ticket history
def get_customer_ticket_history(user_id, limit=10):

    limit = max(1, min(int(limit), 20))

    conn = get_connection()

    try:

        tickets = conn.execute("""
            SELECT
                id,
                subject,
                description,
                status,
                priority,
                source,
                chat_id,
                resolution_notes,
                resolved_at,
                resolution_memory_saved,
                created_at,
                updated_at

            FROM tickets

            WHERE user_id = ?

            ORDER BY id DESC

            LIMIT ?

        """, (
            user_id,
            limit
        )).fetchall()

        return [
            dict(ticket)
            for ticket in tickets
        ]

    finally:

        conn.close()


# Retrieve individual customer ticket
def get_customer_ticket(user_id, ticket_id):

    conn = get_connection()

    try:

        ticket = conn.execute("""
            SELECT
                id,
                subject,
                description,
                status,
                priority,
                source,
                chat_id,
                resolution_notes,
                resolved_at,
                resolution_memory_saved,
                created_at,
                updated_at

            FROM tickets

            WHERE id = ?
            AND user_id = ?

        """, (
            ticket_id,
            user_id
        )).fetchone()

        return dict(ticket) if ticket else None

    finally:

        conn.close()


# Retain ticket experience in Hindsight
def save_ticket_memory(
    user_id,
    ticket_id,
    event="ticket_created"
):

    ticket = get_customer_ticket(
        user_id,
        ticket_id
    )

    if ticket is None:

        return False

    experience = {

        "source": "customer_support_ticket",

        "event": event,

        "ticket_id": ticket["id"],

        "subject": ticket["subject"],

        "reported_issue":
            ticket["description"],

        "recorded_status":
            ticket["status"],

        "recorded_priority":
            ticket["priority"],

        "ticket_source":
            ticket["source"],

        "related_chat_id":
            ticket["chat_id"],

        "agent_reported_resolution":
            ticket["resolution_notes"],

        "resolved_at":
            ticket["resolved_at"],

        "ticket_created_at":
            ticket["created_at"],

        "ticket_updated_at":
            ticket["updated_at"],

        "evidence_note": (
            "This is a historical support ticket record. "
            "Prefer the latest database ticket status. "
            "Resolution notes are agent-reported outcomes, "
            "not independently confirmed customer outcomes. "
            "A resolved status alone does not prove that "
            "a specific troubleshooting step worked."
        )
    }

    try:

        return retain_memory(

            user_id,

            json.dumps(
                experience,
                ensure_ascii=False
            )
        )

    except HindsightMemoryError:

        return False


# Format ticket for AI reasoning
def format_ticket_context(ticket):

    return {

        "ticket_id":
            ticket["id"],

        "subject":
            ticket["subject"],

        "description":
            ticket["description"][:1500],

        "status":
            ticket["status"],

        "priority":
            ticket["priority"],

        "source":
            ticket["source"],

        "agent_reported_resolution":
            ticket["resolution_notes"],

        "resolved_at":
            ticket["resolved_at"],

        "created_at":
            ticket["created_at"],

        "updated_at":
            ticket["updated_at"],

        "resolution_evidence": (
            "Agent-reported, not independently "
            "customer-confirmed"
            if ticket["resolution_notes"]
            else None
        )
    }


# Retrieve recent ticket context for AI
def get_ticket_context(user_id):

    tickets = get_customer_ticket_history(
        user_id,
        limit=10
    )

    return [

        format_ticket_context(ticket)

        for ticket in tickets
    ]
