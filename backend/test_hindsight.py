
import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("HINDSIGHT_API_KEY")
base_url = os.getenv("HINDSIGHT_API_URL")

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

try:
    response = requests.get(
        f"{base_url}/v1/default/banks",
        headers=headers,
        timeout=30
    )

    if response.status_code == 200:
        print("\nHindsight API Connected Successfully!")

        banks = response.json().get("banks", [])

        print("\nAvailable Memory Banks:")

        if not banks:
            print("No memory banks found.")

        for bank in banks:
            print("Bank ID:", bank.get("bank_id"))
            print("Name:", bank.get("name"))

    else:
        print("Connection Failed!")
        print("Status Code:", response.status_code)

except Exception as e:
    print("Error:", e)
