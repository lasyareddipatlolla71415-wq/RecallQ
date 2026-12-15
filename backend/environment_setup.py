
from database import get_connection


def setup_environment():

    conn = get_connection()

    try:

        conn.executescript("""
            CREATE TABLE IF NOT EXISTS customer_environment (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_id INTEGER NOT NULL,

                category TEXT NOT NULL,

                item_name TEXT NOT NULL,

                item_value TEXT NOT NULL,

                source_chat_id INTEGER,

                memory_saved INTEGER NOT NULL DEFAULT 0,

                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY(user_id)
                    REFERENCES users(id),

                FOREIGN KEY(source_chat_id)
                    REFERENCES chats(id),

                UNIQUE(user_id, category, item_name)
            );

            CREATE INDEX IF NOT EXISTS idx_environment_user
            ON customer_environment(user_id);
        """)

        conn.commit()

        print("Customer environment database ready!")
        print("Personalized device tracking enabled!")
        print("Customer environment isolation enabled!")

    finally:

        conn.close()


if __name__ == "__main__":

    setup_environment()
