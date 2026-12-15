
import json

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Literal

from auth import get_current_user
from database import get_connection
from memory import retain_memory
from memory import MemoryError as HindsightMemoryError
from sentiment_service import analyze_sentiment
from ticket_memory import save_ticket_memory


router = APIRouter(
    prefix="/feedback",
    tags=["Feedback and Learning"]
)


PRIORITY_LEVELS = {
    "Low": 1,
    "Medium": 2,
    "High": 3,
    "Critical": 4
}


class FeedbackRequest(BaseModel):

    chat_id: int = Field(gt=0)

    status: Literal["resolved", "not_resolved"]

    actual_result: str = Field(
        min_length=3,
        max_length=2000
    )


# Determine automatic ticket priority
def determine_escalation_priority(
    chat_priority,
    feedback_priority
):

    priorities = [
        "Medium",
        chat_priority,
        feedback_priority
    ]

    valid_priorities = [
        priority
        for priority in priorities
        if priority in PRIORITY_LEVELS
    ]

    return max(
        valid_priorities,
        key=lambda p: PRIORITY_LEVELS[p]
    )


# Create automatic support ticket
def create_escalation_ticket(
    conn,
    user_id,
    chat,
    actual_result,
    analysis
):

    existing_ticket = conn.execute("""
        SELECT id, priority, status, escalation_memory_saved
        FROM tickets
        WHERE chat_id = ? AND user_id = ?
    """, (
        chat["id"],
        user_id
    )).fetchone()

    if existing_ticket:

        return dict(existing_ticket)

    feedback_priority = "Medium"

    if analysis.get("analysis_status") == "success":

        feedback_priority = analysis.get(
            "priority", "Medium"
        )

    chat_priority = "Medium"

    if chat["analysis_status"] == "success":

        chat_priority = chat["suggested_priority"]

    priority = determine_escalation_priority(
        chat_priority,
        feedback_priority
    )

    subject = "Unresolved: " + chat["message"][:180]

    description = (
        "CUSTOMER ISSUE:\n"
        + chat["message"]

        + "\n\nAI SUGGESTED SOLUTION:\n"
        + chat["response"]

        + "\n\nCUSTOMER FEEDBACK:\n"
        + actual_result

        + "\n\nAI SENTIMENT ESTIMATE:\n"
        + str(analysis.get("sentiment", "Unknown"))

        + "\n\nESTIMATED FRUSTRATION:\n"
        + str(analysis.get("frustration", "Unknown"))

        + "\n\nFRUSTRATION SCORE:\n"
        + str(analysis.get("frustration_score"))

        + "\n\nSUGGESTED TICKET PRIORITY:\n"
        + priority

        + "\n\nAI PRIORITY REASON:\n"
        + str(analysis.get("reason", "Unavailable"))
    )

    conn.execute("""
        INSERT INTO tickets
        (
            user_id,
            subject,
            description,
            status,
            priority,
            chat_id,
            source,
            updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(chat_id) DO NOTHING
    """, (
        user_id,
        subject,
        description,
        "Open",
        priority,
        chat["id"],
        "automatic"
    ))

    ticket = conn.execute("""
        SELECT id, priority, status, escalation_memory_saved
        FROM tickets
        WHERE chat_id = ? AND user_id = ?
    """, (
        chat["id"],
        user_id
    )).fetchone()

    if ticket is None:

        raise HTTPException(
            status_code=500,
            detail="Ticket creation failed"
        )

    return dict(ticket)


# Submit feedback and learn from experience
@router.post("/submit")
def submit_feedback(
    data: FeedbackRequest,
    user=Depends(get_current_user)
):

    actual_result = data.actual_result.strip()

    if len(actual_result) < 3:

        raise HTTPException(
            status_code=400,
            detail="Please describe the actual result"
        )

    conn = get_connection()

    try:

        # Verify chat ownership before AI analysis
        chat = conn.execute("""
            SELECT
                id,
                message,
                response,
                sentiment,
                frustration,
                frustration_score,
                suggested_priority,
                analysis_status,
                created_at
            FROM chats
            WHERE id = ? AND user_id = ?
        """, (
            data.chat_id,
            user["id"]
        )).fetchone()

        if chat is None:

            raise HTTPException(
                status_code=404,
                detail="Chat not found"
            )

        existing = conn.execute("""
            SELECT * FROM feedback
            WHERE chat_id = ?
        """, (data.chat_id,)).fetchone()

        if existing and (
            existing["status"] != data.status
            or existing["actual_result"] != actual_result
        ):

            raise HTTPException(
                status_code=409,
                detail="Feedback already submitted"
            )

        # Analyze latest customer feedback
        # before opening a database write transaction
        analysis = analyze_sentiment(
            f"Original issue: {chat['message']}\n"
            f"Resolution status: {data.status}\n"
            f"Latest customer feedback: {actual_result}"
        )

        conn.execute("BEGIN IMMEDIATE")

        # Recheck feedback inside transaction
        existing = conn.execute("""
            SELECT * FROM feedback
            WHERE chat_id = ?
        """, (data.chat_id,)).fetchone()

        if existing:

            if (
                existing["status"] != data.status
                or existing["actual_result"] != actual_result
            ):

                raise HTTPException(
                    status_code=409,
                    detail="Feedback already submitted"
                )

            feedback_id = existing["id"]

            memory_saved = bool(
                existing["memory_saved"]
            )

        else:

            cursor = conn.execute("""
                INSERT INTO feedback
                (
                    chat_id,
                    status,
                    actual_result,
                    memory_saved
                )
                VALUES (?, ?, ?, ?)
            """, (
                data.chat_id,
                data.status,
                actual_result,
                0
            ))

            feedback_id = cursor.lastrowid

            memory_saved = False

        # Automatic intelligent ticket escalation
        ticket = None

        if data.status == "not_resolved":

            ticket = create_escalation_ticket(
                conn,
                user["id"],
                chat,
                actual_result,
                analysis
            )

        ticket_id = (
            ticket["id"] if ticket else None
        )

        ticket_priority = (
            ticket["priority"] if ticket else None
        )

        conn.commit()

        # Store experience in Hindsight
        if not memory_saved:

            experience = {

                "source": "customer_support_feedback",

                "feedback_id": feedback_id,

                "chat_id": data.chat_id,

                "original_interaction_date":
                    chat["created_at"],

                "reported_issue": chat["message"],

                "ai_suggested_solution":
                    chat["response"],

                "customer_feedback": data.status,

                "customer_reported_actual_result":
                    actual_result,

                "original_sentiment_estimate":
                    chat["sentiment"],

                "original_frustration_estimate":
                    chat["frustration"],

                "original_frustration_score":
                    chat["frustration_score"],

                "original_analysis_status":
                    chat["analysis_status"],

                "feedback_sentiment_estimate":
                    analysis.get("sentiment"),

                "feedback_frustration_estimate":
                    analysis.get("frustration"),

                "feedback_frustration_score":
                    analysis.get("frustration_score"),

                "feedback_analysis_status":
                    analysis.get("analysis_status"),

                "ticket_id": ticket_id,

                "ticket_priority": ticket_priority,

                "ticket_status":
                    ticket["status"] if ticket else None,

                "evidence_note": (
                    "Only the actual result was reported "
                    "by the customer. Sentiment and "
                    "frustration are AI estimates, not "
                    "verified emotional states. Do not "
                    "assume every suggested step was "
                    "attempted or successful. Historical "
                    "frustration does not establish the "
                    "customer's current emotional state."
                )
            }

            try:

                memory_saved = retain_memory(
                    user["id"],
                    json.dumps(
                        experience,
                        ensure_ascii=False
                    )
                )

            except HindsightMemoryError:

                memory_saved = False

            if memory_saved:

                conn.execute("""
                    UPDATE feedback
                    SET memory_saved = 1
                    WHERE id = ?
                """, (feedback_id,))

                conn.commit()

        # Synchronize the automatic ticket separately from feedback.
        ticket_memory_saved = None
        if ticket is not None:
            ticket_memory_saved = bool(ticket["escalation_memory_saved"])
            if not ticket_memory_saved:
                try:
                    ticket_memory_saved = save_ticket_memory(
                        user_id=user["id"],
                        ticket_id=ticket_id,
                        event="automatic_escalation"
                    )
                except HindsightMemoryError:
                    ticket_memory_saved = False

                if ticket_memory_saved:
                    conn.execute("""
                        UPDATE tickets
                        SET escalation_memory_saved = 1
                        WHERE id = ? AND user_id = ?
                    """, (ticket_id, user["id"]))
                    conn.commit()

        # Prepare customer response
        if ticket_id is not None:

            message = (
                f"Support ticket #{ticket_id} "
                f"created or already available. "
                f"Priority: {ticket_priority}."
            )

        else:

            message = "Feedback saved successfully."

        if memory_saved:

            message += (
                " Experience learned by Hindsight."
            )

        else:

            message += " Memory learning pending."

        if ticket_memory_saved is True:
            message += " Ticket memory synchronized."
        elif ticket_memory_saved is False:
            message += " Ticket memory synchronization pending."

        return {

            "message": message,

            "ticket_memory_saved": ticket_memory_saved,

            "feedback_id": feedback_id,

            "chat_id": data.chat_id,

            "customer": user["name"],

            "status": data.status,

            "actual_result": actual_result,

            "memory_saved": memory_saved,

            "sentiment": analysis.get("sentiment"),

            "frustration": analysis.get("frustration"),

            "frustration_score":
                analysis.get("frustration_score"),

            "sentiment_status":
                analysis.get("analysis_status"),

            "ticket_created": ticket is not None,

            "ticket_id": ticket_id,

            "ticket_priority": ticket_priority,

            "ticket_status":
                ticket["status"] if ticket else None
        }

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


# Get customer learning history
@router.get("/history")
def feedback_history(
    user=Depends(get_current_user)
):

    conn = get_connection()

    try:

        records = conn.execute("""
            SELECT
                feedback.id,
                feedback.chat_id,
                chats.message,
                feedback.status,
                feedback.actual_result,
                feedback.memory_saved,
                feedback.created_at,

                chats.sentiment,
                chats.frustration,
                chats.frustration_score,
                chats.suggested_priority,
                chats.analysis_status,

                tickets.id AS ticket_id,
                tickets.priority AS ticket_priority,
                tickets.status AS ticket_status,
                tickets.escalation_memory_saved AS ticket_memory_saved

            FROM feedback

            JOIN chats
                ON feedback.chat_id = chats.id

            LEFT JOIN tickets
                ON tickets.chat_id = chats.id
                AND tickets.user_id = chats.user_id

            WHERE chats.user_id = ?

            ORDER BY feedback.id DESC

            LIMIT 100

        """, (user["id"],)).fetchall()

        return {

            "customer": user["name"],

            "total": len(records),

            "feedback": [
                dict(record) for record in records
            ]
        }

    finally:

        conn.close()
