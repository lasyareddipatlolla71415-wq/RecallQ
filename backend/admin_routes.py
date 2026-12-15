
import json

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Literal, Optional

from auth import get_current_user
from database import get_connection

from memory import retain_memory
from memory import MemoryError as HindsightMemoryError

from ticket_memory import save_ticket_memory


router = APIRouter(
    prefix="/admin",
    tags=["Admin Dashboard"]
)


# Verify admin access
def require_admin(user=Depends(get_current_user)):

    if user["role"] != "admin":

        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    return user


# Ticket update schema
class TicketUpdate(BaseModel):

    status: Literal[
        "Open",
        "In Progress",
        "Resolved",
        "Closed"
    ]

    priority: Literal[
        "Low",
        "Medium",
        "High",
        "Critical"
    ]

    resolution_notes: Optional[str] = Field(
        default=None,
        max_length=3000
    )


# Dashboard statistics
@router.get("/stats")
def dashboard_stats(admin=Depends(require_admin)):

    conn = get_connection()

    try:

        def count(query):

            return conn.execute(query).fetchone()[0]

        total_customers = count(
            "SELECT COUNT(*) FROM users WHERE role = 'customer'"
        )

        total_chats = count(
            "SELECT COUNT(*) FROM chats"
        )

        memory_chats = count(
            "SELECT COUNT(*) FROM chats WHERE memory_used = 1"
        )

        total_tickets = count(
            "SELECT COUNT(*) FROM tickets"
        )

        open_tickets = count(
            "SELECT COUNT(*) FROM tickets WHERE status = 'Open'"
        )

        resolved_tickets = count(
            "SELECT COUNT(*) FROM tickets WHERE status = 'Resolved'"
        )

        total_feedback = count(
            "SELECT COUNT(*) FROM feedback"
        )

        resolved_feedback = count(
            "SELECT COUNT(*) FROM feedback WHERE status = 'resolved'"
        )

        learned_experiences = count(
            "SELECT COUNT(*) FROM feedback WHERE memory_saved = 1"
        )

        # Human-agent learning statistics
        agent_resolutions = count("""
            SELECT COUNT(*)
            FROM tickets
            WHERE resolved_at IS NOT NULL
            AND resolution_notes IS NOT NULL
        """)

        learned_resolutions = count("""
            SELECT COUNT(*)
            FROM tickets
            WHERE resolution_memory_saved = 1
        """)

        automatic_tickets = count("""
            SELECT COUNT(*)
            FROM tickets
            WHERE source = 'automatic'
        """)

        manual_tickets = count("""
            SELECT COUNT(*)
            FROM tickets
            WHERE source = 'manual'
        """)

        memory_usage = round(
            memory_chats / total_chats * 100, 2
        ) if total_chats else 0

        resolution_rate = round(
            resolved_feedback / total_feedback * 100, 2
        ) if total_feedback else 0

        return {

            "total_customers": total_customers,

            "total_chats": total_chats,

            "memory_chats": memory_chats,

            "without_memory_chats":
                total_chats - memory_chats,

            "memory_usage_percentage":
                memory_usage,

            "total_tickets": total_tickets,

            "open_tickets": open_tickets,

            "resolved_tickets": resolved_tickets,

            "total_feedback": total_feedback,

            "resolved_feedback": resolved_feedback,

            "learned_experiences":
                learned_experiences,

            "resolution_rate": resolution_rate,

            # New dashboard statistics
            "agent_resolutions":
                agent_resolutions,

            "learned_resolutions":
                learned_resolutions,

            "total_learned_outcomes":
                learned_experiences + learned_resolutions,

            "automatic_tickets":
                automatic_tickets,

            "manual_tickets":
                manual_tickets
        }

    finally:

        conn.close()


# View all customers
@router.get("/customers")
def get_customers(admin=Depends(require_admin)):

    conn = get_connection()

    try:

        customers = conn.execute("""
            SELECT
                id,
                name,
                email,
                created_at
            FROM users
            WHERE role = 'customer'
            ORDER BY id DESC
        """).fetchall()

        return {

            "total": len(customers),

            "customers": [
                dict(customer)
                for customer in customers
            ]
        }

    finally:

        conn.close()


# View all support tickets
@router.get("/tickets")
def all_tickets(admin=Depends(require_admin)):

    conn = get_connection()

    try:

        tickets = conn.execute("""
            SELECT

                tickets.id,

                users.name AS customer,

                users.email,

                tickets.subject,

                tickets.description,

                tickets.status,

                tickets.priority,

                tickets.source,

                tickets.chat_id,

                tickets.resolution_notes,

                tickets.resolved_by,

                agents.name AS resolved_by_name,

                tickets.resolved_at,

                tickets.resolution_memory_saved,

                tickets.created_at,

                tickets.updated_at

            FROM tickets

            JOIN users
                ON tickets.user_id = users.id

            LEFT JOIN users AS agents
                ON tickets.resolved_by = agents.id

            ORDER BY tickets.id DESC

        """).fetchall()

        return {

            "total": len(tickets),

            "tickets": [
                dict(ticket)
                for ticket in tickets
            ]
        }

    finally:

        conn.close()


# Update ticket and learn human-agent resolution
@router.put("/tickets/{ticket_id}")
def update_ticket(
    ticket_id: int,
    data: TicketUpdate,
    admin=Depends(require_admin)
):

    conn = get_connection()

    try:

        conn.execute("BEGIN IMMEDIATE")

        ticket = conn.execute("""
            SELECT *
            FROM tickets
            WHERE id = ?
        """, (
            ticket_id,
        )).fetchone()

        if ticket is None:

            raise HTTPException(
                status_code=404,
                detail="Ticket not found"
            )

        customer_id = ticket["user_id"]

        old_status = ticket["status"]

        old_priority = ticket["priority"]

        old_notes = ticket["resolution_notes"] or ""

        notes = (
            data.resolution_notes.strip()
            if data.resolution_notes is not None
            else old_notes
        )

        memory_saved = bool(
            ticket["resolution_memory_saved"]
        )

        # Require actual resolution details
        if data.status == "Resolved":

            if len(notes) < 10:

                raise HTTPException(
                    status_code=400,
                    detail=(
                        "Please enter actual resolution "
                        "notes of at least 10 characters"
                    )
                )

            resolution_changed = (
                old_status != "Resolved"
                or notes != old_notes
            )

            if resolution_changed:

                conn.execute("""
                    UPDATE tickets

                    SET status = ?,
                        priority = ?,
                        resolution_notes = ?,
                        resolved_by = ?,
                        resolved_at = CURRENT_TIMESTAMP,
                        resolution_memory_saved = 0,
                        updated_at = CURRENT_TIMESTAMP

                    WHERE id = ?

                """, (
                    data.status,
                    data.priority,
                    notes,
                    admin["id"],
                    ticket_id
                ))

                memory_saved = False

            else:

                conn.execute("""
                    UPDATE tickets

                    SET priority = ?,
                        updated_at = CURRENT_TIMESTAMP

                    WHERE id = ?

                """, (
                    data.priority,
                    ticket_id
                ))

        else:

            # Reopening invalidates the current
            # resolution record
            if data.status in ["Open", "In Progress"]:

                conn.execute("""
                    UPDATE tickets

                    SET status = ?,
                        priority = ?,
                        resolution_notes = NULL,
                        resolved_by = NULL,
                        resolved_at = NULL,
                        resolution_memory_saved = 0,
                        updated_at = CURRENT_TIMESTAMP

                    WHERE id = ?

                """, (
                    data.status,
                    data.priority,
                    ticket_id
                ))

                memory_saved = False

            else:

                # Closed tickets preserve existing
                # resolution details
                conn.execute("""
                    UPDATE tickets

                    SET status = ?,
                        priority = ?,
                        updated_at = CURRENT_TIMESTAMP

                    WHERE id = ?

                """, (
                    data.status,
                    data.priority,
                    ticket_id
                ))

        conn.commit()

        updated_ticket = conn.execute("""
            SELECT *
            FROM tickets
            WHERE id = ?
        """, (
            ticket_id,
        )).fetchone()

        updated_ticket = dict(updated_ticket)

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()

    # Retain ticket status changes in Hindsight
    ticket_memory_saved = None

    if (
        old_status != data.status
        or old_priority != data.priority
    ):

        try:

            ticket_memory_saved = save_ticket_memory(
                user_id=customer_id,
                ticket_id=ticket_id,
                event="admin_ticket_updated"
            )

        except Exception:

            ticket_memory_saved = False

    # Learn actual human-agent resolution
    if data.status == "Resolved" and not memory_saved:

        experience = {

            "source": "human_agent_resolution",

            "ticket_id": ticket_id,

            "reported_issue":
                updated_ticket["subject"],

            "ticket_description":
                updated_ticket["description"],

            "agent_reported_resolution":
                updated_ticket["resolution_notes"],

            "resolution_status":
                "Resolved",

            "resolved_at":
                updated_ticket["resolved_at"],

            "evidence_note": (
                "This resolution was reported by a "
                "human support agent. It is not "
                "independently confirmed by the "
                "customer. Prefer the latest ticket "
                "status if the ticket was reopened. "
                "Do not assume this solution applies "
                "to unrelated issues."
            )
        }

        try:

            memory_saved = retain_memory(
                customer_id,
                json.dumps(
                    experience,
                    ensure_ascii=False
                )
            )

        except HindsightMemoryError:

            memory_saved = False

        if memory_saved:

            conn = get_connection()

            try:

                cursor = conn.execute("""
                    UPDATE tickets

                    SET resolution_memory_saved = 1

                    WHERE id = ?
                    AND status = 'Resolved'
                    AND resolution_notes = ?
                    AND resolved_at = ?

                """, (
                    ticket_id,
                    updated_ticket["resolution_notes"],
                    updated_ticket["resolved_at"]
                ))

                conn.commit()

                memory_saved = cursor.rowcount == 1

            finally:

                conn.close()

    message = "Ticket updated successfully."

    if data.status == "Resolved":

        if memory_saved:

            message += (
                " Human-agent resolution "
                "learned by Hindsight."
            )

        else:

            message += (
                " Resolution saved. "
                "Memory synchronization pending."
            )

    return {

        "message": message,

        "ticket_id": ticket_id,

        "status": data.status,

        "priority": data.priority,

        "resolution_notes":
            updated_ticket["resolution_notes"],

        "resolved_by":
            updated_ticket["resolved_by"],

        "resolved_at":
            updated_ticket["resolved_at"],

        "resolution_memory_saved":
            memory_saved,

        "ticket_memory_saved":
            ticket_memory_saved
    }
