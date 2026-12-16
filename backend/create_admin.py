
import os
import uuid

from getpass import getpass
from database import get_connection
from auth import password_hasher


def save_admin(email, hashed_password):

    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        existing = conn.execute(
            "SELECT id, role FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if existing:
            if existing["role"] != "admin":
                raise RuntimeError(
                    "Admin email belongs to a non-admin account."
                )

            print("Admin account already exists.")
            return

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
                "RecallIQ Admin",
                email,
                hashed_password,
                "admin",
                "recallq-" + uuid.uuid4().hex
            )
        )

        conn.commit()

        print("Admin account created successfully!")
        print("Admin ID:", cursor.lastrowid)
        print("Role: admin")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# Local admin creation
def create_admin():

    email = "admin@recallq.com"

    password = getpass("Enter admin password: ")
    confirm = getpass("Confirm admin password: ")

    if password != confirm:
        print("Passwords do not match!")
        return

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return

    hashed_password = password_hasher.hash(password)

    save_admin(email, hashed_password)


# Cloud admin creation
def bootstrap_admin():

    email = os.getenv("ADMIN_EMAIL", "").strip().lower()
    hashed_password = os.getenv(
        "ADMIN_PASSWORD_HASH", ""
    ).strip()

    if not email and not hashed_password:
        return

    if not email or not hashed_password:
        raise RuntimeError(
            "Incomplete admin environment configuration."
        )

    if not hashed_password.startswith("$argon2id$"):
        raise RuntimeError(
            "Invalid admin password hash configuration."
        )

    save_admin(email, hashed_password)


if __name__ == "__main__":
    create_admin()
