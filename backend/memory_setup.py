import uuid
from database import get_connection


def setup_memory_banks():
    conn = get_connection()

    try:
        columns = conn.execute(
            "PRAGMA table_info(users)"
        ).fetchall()

        column_names = [column["name"] for column in columns]

        if "memory_bank_id" not in column_names:
            conn.execute(
                "ALTER TABLE users ADD COLUMN memory_bank_id TEXT"
            )

        users = conn.execute(
            """
            SELECT id FROM users
            WHERE memory_bank_id IS NULL
            """
        ).fetchall()

        for user in users:
            bank_id = "recallq-" + uuid.uuid4().hex

            conn.execute(
                """
                UPDATE users
                SET memory_bank_id = ?
                WHERE id = ?
                """,
                (bank_id, user["id"])
            )

        conn.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_users_memory_bank
            ON users(memory_bank_id)
            """
        )

        conn.commit()

        print("Memory bank column ready!")
        print("Existing customers assigned unique memory IDs!")
        print("Memory database setup successful!")

    finally:
        conn.close()


if __name__ == "__main__":
    setup_memory_banks()