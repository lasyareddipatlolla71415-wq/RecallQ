from database import get_connection


def setup_sentiment():

    conn = get_connection()

    try:

        columns = conn.execute(
            "PRAGMA table_info(chats)"
        ).fetchall()

        column_names = [
            column["name"] for column in columns
        ]

        new_columns = {
            "sentiment": "TEXT DEFAULT 'Unknown'",
            "frustration": "TEXT DEFAULT 'Unknown'",
            "frustration_score": "INTEGER",
            "suggested_priority": "TEXT DEFAULT 'Medium'",
            "response_tone": "TEXT",
            "sentiment_reason": "TEXT",
            "analysis_status": "TEXT DEFAULT 'not_analyzed'"
        }

        for name, definition in new_columns.items():

            if name not in column_names:

                conn.execute(
                    f"ALTER TABLE chats ADD COLUMN "
                    f"{name} {definition}"
                )

        conn.commit()

        print("Sentiment database setup successful!")
        print("Customer frustration tracking enabled!")
        print("Ticket priority fields ready!")
        print("Existing chat history preserved!")

    finally:

        conn.close()


if __name__ == "__main__":

    setup_sentiment()