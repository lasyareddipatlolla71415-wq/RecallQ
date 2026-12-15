
from database import get_connection


def get_recent_conversations(user_id, limit=5):

    limit = max(1, min(int(limit), 10))

    conn = get_connection()

    try:

        records = conn.execute("""
            SELECT
                id,
                message,
                response,
                sentiment,
                frustration,
                created_at

            FROM chats

            WHERE user_id = ?

            ORDER BY id DESC

            LIMIT ?

        """, (
            user_id,
            limit
        )).fetchall()

        conversations = []

        for record in reversed(records):

            conversations.append({

                "chat_id": record["id"],

                "customer_message":
                    record["message"][:2000],

                "assistant_response":
                    record["response"][:3000],

                "sentiment_estimate":
                    record["sentiment"],

                "frustration_estimate":
                    record["frustration"],

                "created_at":
                    record["created_at"]
            })

        return conversations

    finally:

        conn.close()
