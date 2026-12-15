from database import get_connection


def setup_escalation_memory():

    conn = get_connection()

    try:

        columns = [
            row["name"]
            for row in conn.execute(
                "PRAGMA table_info(tickets)"
            ).fetchall()
        ]

        if "escalation_memory_saved" not in columns:

            conn.execute("""
                ALTER TABLE tickets
                ADD COLUMN escalation_memory_saved
                INTEGER NOT NULL DEFAULT 0
            """)

            conn.commit()

        print("Escalation memory column is ready.")

    finally:

        conn.close()


if __name__ == "__main__":
    setup_escalation_memory()