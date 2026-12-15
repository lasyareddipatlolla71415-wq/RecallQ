
from database import get_connection


def setup_resolution():

    conn = get_connection()

    try:

        columns = conn.execute(
            "PRAGMA table_info(tickets)"
        ).fetchall()

        column_names = [
            column["name"]
            for column in columns
        ]

        new_columns = {

            "resolution_notes":
                "TEXT",

            "resolved_by":
                "INTEGER REFERENCES users(id)",

            "resolved_at":
                "DATETIME",

            "resolution_memory_saved":
                "INTEGER NOT NULL DEFAULT 0",

            "updated_at":
                "DATETIME"
        }

        for name, definition in new_columns.items():

            if name not in column_names:

                conn.execute(
                    f"ALTER TABLE tickets "
                    f"ADD COLUMN {name} {definition}"
                )

        conn.execute("""
            UPDATE tickets
            SET updated_at = created_at
            WHERE updated_at IS NULL
        """)

        conn.commit()

        print("Resolution database setup successful!")

        print("Human-agent solution tracking enabled!")

        print("Resolution memory fields ready!")

        print("Existing ticket records preserved!")

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


if __name__ == "__main__":

    setup_resolution()
