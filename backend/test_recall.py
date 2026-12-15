
import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("HINDSIGHT_API_KEY")
base_url = os.getenv("HINDSIGHT_API_URL")
bank_id = os.getenv("HINDSIGHT_BANK_ID")

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

data = {
    "query": "What solution worked for Rahul CUST001 when his Wi-Fi kept disconnecting?",
    "max_tokens": 1024
}

try:
    response = requests.post(
        f"{base_url}/v1/default/banks/{bank_id}/memories/recall",
        headers=headers,
        json=data,
        timeout=60
    )

    if response.ok:
        memories = response.json().get("results", [])

        print("\nHindsight Recall API Connected!")
        print("Memories Found:", len(memories))

        if memories:
            print("\nRetrieved Customer Memories:\n")

            for i, memory in enumerate(memories, 1):
                print(f"Memory {i}:")
                print(memory.get("text"))
                print()

        else:
            print("No relevant memories found.")

    else:
        print("Recall Failed!")
        print("Status Code:", response.status_code)
        print(response.text)

except Exception as e:
    print("Error:", e)
