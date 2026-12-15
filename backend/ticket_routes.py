
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Literal

from auth import get_current_user
from database import get_connection
from sentiment_service import analyze_sentiment

from ticket_memory import (
    save_ticket_memory,
    get_customer_ticket_history,
    get_customer_ticket
)


router = APIRouter(
    prefix="/tickets",
    tags=["Support Tickets"]
)


PRIORITY_LEVELS = {

    "Low": 1,
    "Medium": 2,
    "High": 3,
    "Critical": 4
}


# Ticket request schema
class TicketRequest(BaseModel):

    subject: str = Field(
        min_length=3,
        max_length=200
    )

    description: str = Field(
        min_length=5,
        max_length=3000
    )

    priority: Literal[
        "Low",
        "Medium",
        "High",
        "Critical"
    ] = "Medium"


# Determine intelligent ticket priority
def determine_priority(
    selected_priority,
    suggested_priority
):

    if suggested_priority not in PRIORITY_LEVELS:

        suggested_priority = "Medium"

    return max(

        selected_priority,

        suggested_priority,

        key=lambda priority: PRIORITY_LEVELS[priority]
    )


# Create customer support ticket
@router.post("/create")
def create_ticket(
    data: TicketRequest,
    user=Depends(get_current_user)
):

    subject = data.subject.strip()

    description = data.description.strip()

    if len(subject) < 3:

        raise HTTPException(
            status_code=400,
            detail="Enter a valid ticket subject"
        )

    if len(description) < 5:

        raise HTTPException(
            status_code=400,
            detail="Enter a valid description"
        )

    # Analyze customer issue
    analysis = analyze_sentiment(

        f"Subject: {subject}\n"
        f"Description: {description}"
    )

    suggested_priority = analysis.get(
        "priority", "Medium"
    )

    analysis_status = analysis.get(
        "analysis_status", "unavailable"
    )

    priority = data.priority

    if analysis_status == "success":

        priority = determine_priority(

            data.priority,

            suggested_priority
        )

    # Store support ticket
    conn = get_connection()

    try:

        cursor = conn.execute("""
            INSERT INTO tickets (

                user_id,
                subject,
                description,
                status,
                priority,
                source,
                updated_at

            )

            VALUES (
                ?, ?, ?, 'Open', ?, 'manual',
                CURRENT_TIMESTAMP
            )

        """, (

            user["id"],

            subject,

            description,

            priority
        ))

        ticket_id = cursor.lastrowid

        conn.commit()

    finally:

        conn.close()

    # Retain ticket in Hindsight
    try:

        memory_saved = save_ticket_memory(

            user_id=user["id"],

            ticket_id=ticket_id,

            event="manual_ticket_created"
        )

    except Exception:

        memory_saved = False

    message = "Support ticket created successfully."

    if memory_saved:

        message += " Ticket retained in Hindsight."

    else:

        message += " Ticket memory synchronization failed."

    return {

        "message": message,

        "ticket_id": ticket_id,

        "customer": user["name"],

        "subject": subject,

        "description": description,

        "status": "Open",

        "source": "manual",

        "priority": priority,

        "selected_priority": data.priority,

        "ai_suggested_priority":
            suggested_priority,

        "priority_upgraded": (
            priority != data.priority
        ),

        "sentiment": analysis.get(
            "sentiment", "Unknown"
        ),

        "frustration": analysis.get(
            "frustration", "Unknown"
        ),

        "frustration_score": analysis.get(
            "frustration_score"
        ),

        "priority_reason": analysis.get(
            "reason", ""
        ),

        "analysis_status": analysis_status,

        "memory_saved": memory_saved,

        "memory_status": (
            "retained"
            if memory_saved
            else "unavailable"
        )
    }


# View all customer tickets
@router.get("/my-tickets")
def my_tickets(
    user=Depends(get_current_user)
):

    conn = get_connection()

    try:

        records = conn.execute("""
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

        """, (
            user["id"],
        )).fetchall()

        tickets = [
            dict(record)
            for record in records
        ]

        return {

            "customer": user["name"],

            "total": len(tickets),

            "tickets": tickets
        }

    finally:

        conn.close()


# View individual customer ticket
@router.get("/{ticket_id}")
def ticket_details(
    ticket_id: int,
    user=Depends(get_current_user)
):

    ticket = get_customer_ticket(

        user_id=user["id"],

        ticket_id=ticket_id
    )

    if ticket is None:

        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return {

        "customer": user["name"],

        "ticket": ticket
    }
