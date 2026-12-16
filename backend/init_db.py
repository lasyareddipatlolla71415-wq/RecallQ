
import uuid

from database import create_tables, get_connection


def add_column(conn, table, column, definition):
    columns = [
        row["name"]
        for row in conn.execute(
            f"PRAGMA table_info({table})"
        ).fetchall()
    ]

    if column not in columns:
        conn.execute(
            f"ALTER TABLE {table} "
            f"ADD COLUMN {column} {definition}"
        )
        print(f"Added {table}.{column}")


def initialize_database():

    # 1. Create basic database tables
    create_tables()

    conn = get_connection()

    try:
        # 2. Customer memory isolation
        add_column(
            conn, "users", "memory_bank_id", "TEXT"
        )

        users = conn.execute("""
            SELECT id FROM users
            WHERE memory_bank_id IS NULL
               OR memory_bank_id = ''
        """).fetchall()

        for user in users:
            bank_id = "recallq-" + uuid.uuid4().hex

            conn.execute("""
                UPDATE users
                SET memory_bank_id = ?
                WHERE id = ?
            """, (bank_id, user["id"]))

        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_users_memory_bank
            ON users(memory_bank_id)
        """)

        print("Customer memory isolation ready.")

        # 3. Automatic ticket escalation
        add_column(
            conn, "tickets", "chat_id",
            "INTEGER REFERENCES chats(id)"
        )

        add_column(
            conn, "tickets", "source",
            "TEXT NOT NULL DEFAULT 'manual'"
        )

        add_column(
            conn, "tickets", "escalation_memory_saved",
            "INTEGER NOT NULL DEFAULT 0"
        )

        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_ticket_chat_id ON tickets(chat_id)
        """)

        print("Automatic escalation ready.")

        # 4. Sentiment and frustration analysis
        sentiment_columns = {
            "sentiment": "TEXT DEFAULT 'Unknown'",
            "frustration": "TEXT DEFAULT 'Unknown'",
            "frustration_score": "INTEGER",
            "suggested_priority": "TEXT DEFAULT 'Medium'",
            "response_tone": "TEXT",
            "sentiment_reason": "TEXT",
            "analysis_status": "TEXT DEFAULT 'not_analyzed'"
        }

        for column, definition in sentiment_columns.items():
            add_column(
                conn, "chats", column, definition
            )

        print("Sentiment analysis ready.")

        # 5. Customer environment memory
        conn.execute("""
            CREATE TABLE IF NOT EXISTS customer_environment (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id),
                category TEXT NOT NULL,
                item_name TEXT NOT NULL,
                item_value TEXT NOT NULL,
                source_chat_id INTEGER REFERENCES chats(id),
                memory_saved INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, category, item_name)
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_environment_user
            ON customer_environment(user_id)
        """)

        print("Customer environment memory ready.")

        # 6. Human-agent resolution learning
        resolution_columns = {
            "resolution_notes": "TEXT",
            "resolved_by": "INTEGER REFERENCES users(id)",
            "resolved_at": "DATETIME",
            "resolution_memory_saved":
                "INTEGER NOT NULL DEFAULT 0",
            "updated_at": "DATETIME"
        }

        for column, definition in resolution_columns.items():
            add_column(
                conn, "tickets", column, definition
            )

        conn.execute("""
            UPDATE tickets
            SET updated_at = created_at
            WHERE updated_at IS NULL
        """)

        print("Human-agent resolution learning ready.")

        # 7. Save all database changes
        conn.commit()

        print("----------------------------------------")
        print("RecallIQ database initialized successfully.")
        print("----------------------------------------")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    initialize_database()
