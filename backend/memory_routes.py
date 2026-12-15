
from fastapi import APIRouter, Depends

from auth import get_current_user
from database import get_connection


router = APIRouter(
    prefix="/memory",
    tags=["Memory Timeline"]
)


# Customer learning timeline
@router.get("/timeline")
def memory_timeline(
    user=Depends(get_current_user)
):

    conn = get_connection()

    events = []

    try:

        # 1. Customer feedback experiences
        feedback_records = conn.execute("""
            SELECT
                feedback.id,
                feedback.chat_id,
                feedback.status,
                feedback.actual_result,
                feedback.memory_saved,
                feedback.created_at,
                chats.message,
                chats.frustration,
                chats.frustration_score

            FROM feedback

            JOIN chats
                ON feedback.chat_id = chats.id

            WHERE chats.user_id = ?

            ORDER BY feedback.id DESC

            LIMIT 100

        """, (
            user["id"],
        )).fetchall()

        for record in feedback_records:

            resolved = (
                record["status"] == "resolved"
            )

            events.append({

                "id": f"feedback-{record['id']}",

                "type": (
                    "successful_solution"
                    if resolved
                    else "failed_experience"
                ),

                "title": (
                    "Successful solution learned"
                    if resolved
                    else "Unresolved experience recorded"
                ),

                "issue": record["message"],

                "description":
                    record["actual_result"],

                "frustration":
                    record["frustration"],

                "frustration_score":
                    record["frustration_score"],

                "memory_saved":
                    bool(record["memory_saved"]),

                "source": "Customer feedback",

                "created_at":
                    record["created_at"]
            })

        # 2. Customer environment memory
        environment_records = conn.execute("""
            SELECT
                id,
                category,
                item_name,
                item_value,
                memory_saved,
                updated_at

            FROM customer_environment

            WHERE user_id = ?

        """, (
            user["id"],
        )).fetchall()

        for record in environment_records:

            item_name = (
                record["item_name"]
                .replace("_", " ")
                .title()
            )

            events.append({

                "id": f"environment-{record['id']}",

                "type": "environment",

                "title": f"{item_name} remembered",

                "description":
                    record["item_value"],

                "category":
                    record["category"],

                "memory_saved":
                    bool(record["memory_saved"]),

                "source": "Customer environment",

                "created_at":
                    record["updated_at"]
            })

        # 3. Support ticket history
        tickets = conn.execute("""
            SELECT
                id,
                subject,
                status,
                priority,
                source,
                created_at,
                updated_at,
                resolution_notes,
                resolved_at,
                resolution_memory_saved

            FROM tickets

            WHERE user_id = ?

            ORDER BY id DESC

            LIMIT 100

        """, (
            user["id"],
        )).fetchall()

        for ticket in tickets:

            events.append({

                "id": f"ticket-{ticket['id']}",

                "type": "support_ticket",

                "title": (
                    f"Support ticket #{ticket['id']}"
                ),

                "description":
                    ticket["subject"],

                "status": ticket["status"],

                "priority": ticket["priority"],

                "ticket_source":
                    ticket["source"],

                "memory_saved": None,

                "source": "Support ticket",

                "created_at":
                    ticket["created_at"]
            })

            # 4. Human-agent resolution memory
            if (
                ticket["resolution_notes"]
                and ticket["resolved_at"]
            ):

                events.append({

                    "id": (
                        f"resolution-{ticket['id']}"
                    ),

                    "type": "agent_resolution",

                    "title":
                        "Human-agent resolution recorded",

                    "issue":
                        ticket["subject"],

                    "description":
                        ticket["resolution_notes"],

                    "ticket_id":
                        ticket["id"],

                    "memory_saved": bool(
                        ticket["resolution_memory_saved"]
                    ),

                    "source": "Human support agent",

                    "created_at":
                        ticket["resolved_at"]
                })

        # Sort latest experiences first
        events.sort(
            key=lambda event: (
                event["created_at"] or ""
            ),
            reverse=True
        )

        return {

            "customer": user["name"],

            "total": len(events),

            "synced_memories": sum(
                1 for event in events
                if event["memory_saved"] is True
            ),

            "pending_memories": sum(
                1 for event in events
                if event["memory_saved"] is False
            ),

            "timeline": events
        }

    finally:

        conn.close()


# Customer memory statistics
@router.get("/stats")
def memory_stats(
    user=Depends(get_current_user)
):

    conn = get_connection()

    try:

        def count(query):

            return conn.execute(
                query,
                (user["id"],)
            ).fetchone()[0]

        successful_solutions = count("""
            SELECT COUNT(*)
            FROM feedback
            JOIN chats
                ON feedback.chat_id = chats.id
            WHERE chats.user_id = ?
            AND feedback.status = 'resolved'
            AND feedback.memory_saved = 1
        """)

        failed_experiences = count("""
            SELECT COUNT(*)
            FROM feedback
            JOIN chats
                ON feedback.chat_id = chats.id
            WHERE chats.user_id = ?
            AND feedback.status = 'not_resolved'
            AND feedback.memory_saved = 1
        """)

        environment_memories = count("""
            SELECT COUNT(*)
            FROM customer_environment
            WHERE user_id = ?
            AND memory_saved = 1
        """)

        agent_resolutions = count("""
            SELECT COUNT(*)
            FROM tickets
            WHERE user_id = ?
            AND resolution_memory_saved = 1
        """)

        memory_conversations = count("""
            SELECT COUNT(*)
            FROM chats
            WHERE user_id = ?
            AND memory_used = 1
        """)

        total_conversations = count("""
            SELECT COUNT(*)
            FROM chats
            WHERE user_id = ?
        """)

        total_learned = (
            successful_solutions
            + failed_experiences
            + environment_memories
            + agent_resolutions
        )

        return {

            "customer": user["name"],

            "successful_solutions":
                successful_solutions,

            "failed_experiences":
                failed_experiences,

            "environment_memories":
                environment_memories,

            "agent_resolutions":
                agent_resolutions,

            "total_learned":
                total_learned,

            "memory_conversations":
                memory_conversations,

            "total_conversations":
                total_conversations,

            "memory_usage_percentage": round(
                memory_conversations
                / total_conversations * 100,
                2
            ) if total_conversations else 0
        }

    finally:

        conn.close()
