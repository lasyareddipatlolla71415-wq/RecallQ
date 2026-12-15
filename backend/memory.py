import os
import requests

from pathlib import Path
from dotenv import load_dotenv
from database import get_connection

load_dotenv(Path(__file__).resolve().parent / ".env")

API_KEY = os.getenv("HINDSIGHT_API_KEY")
BASE_URL = os.getenv("HINDSIGHT_API_URL", "").rstrip("/")

if not API_KEY or not BASE_URL:
    raise RuntimeError("Hindsight configuration missing")

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}


class MemoryError(Exception):
    pass


# Get customer's unique memory bank
def get_memory_bank(user_id):

    conn = get_connection()

    try:
        user = conn.execute(
            """
            SELECT memory_bank_id
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

        if user is None or not user["memory_bank_id"]:
            raise MemoryError("Customer memory bank not found")

        return user["memory_bank_id"]

    finally:
        conn.close()


# Send request to Hindsight
def memory_request(url, data):

    try:
        response = requests.post(
            url,
            headers=HEADERS,
            json=data,
            timeout=60
        )

        response.raise_for_status()

        return response.json()

    except (requests.RequestException, ValueError):
        raise MemoryError("Hindsight service unavailable") from None


# Save customer experience
def retain_memory(user_id, content):

    bank_id = get_memory_bank(user_id)

    url = f"{BASE_URL}/v1/default/banks/{bank_id}/memories"

    payload = {
        "items": [
            {
                "content": content,
                "context": "customer_support_feedback"
            }
        ],
        "async": False
    }

    result = memory_request(url, payload)

    if result.get("success") is not True:
        raise MemoryError("Memory could not be saved")

    return True


# Recall customer's previous experiences
def recall_memory(user_id, query):

    bank_id = get_memory_bank(user_id)

    url = f"{BASE_URL}/v1/default/banks/{bank_id}/memories/recall"

    payload = {
        "query": query,
        "max_tokens": 2048
    }

    result = memory_request(url, payload)

    return [
        item["text"]
        for item in result.get("results", [])
        if item.get("text")
    ]