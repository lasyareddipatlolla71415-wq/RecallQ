
import requests
import secrets
from getpass import getpass
from demo_data import DEMO_CUSTOMERS

BASE_URL = "http://127.0.0.1:8000"

PASSWORD = getpass("Enter demo accounts password: ")

if len(PASSWORD) < 12:
    raise SystemExit("Use at least 12 characters.")

RUN_ID = secrets.token_hex(3)


def request(path, data, token=None):

    headers = {}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    response = requests.post(
        BASE_URL + path,
        json=data,
        headers=headers,
        timeout=300
    )

    if not response.ok:
        raise RuntimeError(
            f"{path}: HTTP {response.status_code}"
        )

    return response.json()


def create_demo_customer(customer):

    email = customer["email"].replace(
        "@", f"+{RUN_ID}@"
    )

    print("\n" + "=" * 50)
    print("Creating:", customer["name"])

    request("/auth/register", {
        "name": customer["name"],
        "email": email,
        "password": PASSWORD
    })

    login = request("/auth/login", {
        "email": email,
        "password": PASSWORD
    })

    token = login["access_token"]

    print("Account created:", email)

    message = (
        f"I use {customer['device']} with "
        f"{customer['operating_system']}. "
        f"My issue is {customer['issue']}. "
        f"I already tried {customer['failed_solution']}, "
        "but it did not work. Please help."
    )

    chat = request("/chat/send", {
        "message": message,
        "use_memory": True
    }, token)

    print("Conversation created:", chat["chat_id"])

    feedback = request("/feedback/submit", {
        "chat_id": chat["chat_id"],
        "status": "resolved",
        "actual_result": (
            f"Simulated demo outcome: "
            f"{customer['failed_solution']} did not work. "
            f"{customer['successful_solution']} "
            "solved the issue."
        )
    }, token)

    print("Feedback saved.")

    if feedback.get("memory_saved"):
        print("Hindsight memory saved successfully.")
    else:
        print("WARNING: Hindsight synchronization pending.")

    return bool(feedback.get("memory_saved"))


if __name__ == "__main__":

    print("\nRecallIQ Synthetic Demo Data Seeder")

    completed = 0
    synced = 0

    for customer in DEMO_CUSTOMERS:

        try:
            if create_demo_customer(customer):
                synced += 1

            completed += 1

        except Exception as error:
            print("FAILED:", customer["name"])
            print(str(error))

    print("\n" + "=" * 50)
    print("DEMO SEEDING SUMMARY")
    print("Completed customers:", completed)
    print("Hindsight memories synced:", synced)
    print("Total planned:", len(DEMO_CUSTOMERS))
    print("Run ID:", RUN_ID)
    print("=" * 50)
