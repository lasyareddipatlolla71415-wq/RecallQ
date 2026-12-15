
import json

from database import get_connection
from environment_service import extract_environment
from memory import retain_memory
from memory import MemoryError as HindsightMemoryError


# Save customer environment details
def save_environment(user_id, chat_id, message):

    extraction = extract_environment(message)

    items = extraction["items"]

    saved_items = []

    conn = get_connection()

    try:

        # Verify customer owns the conversation
        chat = conn.execute("""
            SELECT id, created_at
            FROM chats
            WHERE id = ? AND user_id = ?
        """, (
            chat_id,
            user_id
        )).fetchone()

        if chat is None:

            return {
                "items": [],
                "total": 0,
                "memory_saved": 0,
                "status": "invalid_chat"
            }

        for item in items:

            category = item["category"]
            item_name = item["item_name"]
            item_value = item["item_value"]

            conn.execute("BEGIN IMMEDIATE")

            existing = conn.execute("""
                SELECT *
                FROM customer_environment
                WHERE user_id = ?
                AND category = ?
                AND item_name = ?
            """, (
                user_id,
                category,
                item_name
            )).fetchone()

            # Prevent older conversations from
            # overwriting newer device information
            if existing:

                previous_chat_id = (
                    existing["source_chat_id"] or 0
                )

                if previous_chat_id > chat_id:

                    conn.commit()
                    continue

            # Avoid duplicate memory retention
            if existing and (
                existing["item_value"].casefold()
                == item_value.casefold()
                and existing["memory_saved"] == 1
            ):

                conn.commit()
                continue

            previous_value = (
                existing["item_value"]
                if existing else None
            )

            # Insert or update environment details
            conn.execute("""
                INSERT INTO customer_environment
                (
                    user_id,
                    category,
                    item_name,
                    item_value,
                    source_chat_id,
                    memory_saved
                )
                VALUES (?, ?, ?, ?, ?, 0)

                ON CONFLICT(
                    user_id,
                    category,
                    item_name
                )

                DO UPDATE SET

                    item_value = excluded.item_value,

                    source_chat_id =
                        excluded.source_chat_id,

                    memory_saved = 0,

                    updated_at = CURRENT_TIMESTAMP

            """, (
                user_id,
                category,
                item_name,
                item_value,
                chat_id
            ))

            conn.commit()

            # Prepare Hindsight memory
            experience = {

                "source":
                    "customer_environment",

                "category":
                    category,

                "item_name":
                    item_name,

                "current_reported_value":
                    item_value,

                "previous_recorded_value":
                    previous_value,

                "source_chat_id":
                    chat_id,

                "reported_at":
                    chat["created_at"],

                "evidence_note": (
                    "This technical environment detail "
                    "was extracted from the customer's "
                    "message. Prefer the most recently "
                    "reported value when older details "
                    "conflict. Do not assume the customer "
                    "still uses a historical device."
                )
            }

            memory_saved = False

            try:

                memory_saved = retain_memory(
                    user_id,
                    json.dumps(
                        experience,
                        ensure_ascii=False
                    )
                )

            except HindsightMemoryError:

                memory_saved = False

            if memory_saved:

                conn.execute("""
                    UPDATE customer_environment

                    SET memory_saved = 1

                    WHERE user_id = ?
                    AND category = ?
                    AND item_name = ?
                    AND item_value = ?
                    AND source_chat_id = ?

                """, (
                    user_id,
                    category,
                    item_name,
                    item_value,
                    chat_id
                ))

                conn.commit()

            saved_items.append({

                "category": category,

                "item_name": item_name,

                "item_value": item_value,

                "previous_value": previous_value,

                "memory_saved": memory_saved
            })

        return {

            "items": saved_items,

            "total": len(saved_items),

            "memory_saved": sum(
                1 for item in saved_items
                if item["memory_saved"]
            ),

            "status":
                extraction["extraction_status"]
        }

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


# Retrieve customer's current environment
def get_customer_environment(user_id):

    conn = get_connection()

    try:

        records = conn.execute("""
            SELECT

                id,
                category,
                item_name,
                item_value,
                source_chat_id,
                memory_saved,
                created_at,
                updated_at

            FROM customer_environment

            WHERE user_id = ?

            ORDER BY category, item_name

        """, (
            user_id,
        )).fetchall()

        return [
            dict(record)
            for record in records
        ]

    finally:

        conn.close()
