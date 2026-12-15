import uuid

from getpass import getpass
from database import get_connection
from auth import password_hasher


def create_admin():

    name = "RecallQ Admin"
    email = "admin@recallq.com"

    conn = get_connection()

    try:

        existing = conn.execute(
            "SELECT id, role FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if existing:
            print("Email already exists.")
            print("Existing account role:", existing["role"])
            return

        password = getpass("Enter admin password: ")
        confirm = getpass("Confirm admin password: ")

        if password != confirm:
            print("Passwords do not match!")
            return

        if len(password) < 12:
            print("Password must contain at least 12 characters.")
            return

        hashed_password = password_hasher.hash(password)

        memory_bank_id = "recallq-" + uuid.uuid4().hex

        cursor = conn.execute(
            """
            INSERT INTO users
            (
                name,
                email,
                password_hash,
                role,
                memory_bank_id
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                name,
                email,
                hashed_password,
                "admin",
                memory_bank_id
            )
        )

        conn.commit()

        print("\n===== ADMIN ACCOUNT CREATED =====")
        print("Admin ID:", cursor.lastrowid)
        print("Name:", name)
        print("Email:", email)
        print("Role: admin")
        print("Admin account created successfully!")

    finally:

        conn.close()


if __name__ == "__main__":
    create_admin()