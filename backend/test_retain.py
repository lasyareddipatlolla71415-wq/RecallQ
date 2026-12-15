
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
    "items": [
        {
            "content": (
                "Customer CUST001 named Rahul reported "
                "frequent Wi-Fi disconnections. "
                "Restarting the router did not work. "
                "Updating the router firmware solved the issue. "
                "The customer confirmed the solution worked."
            ),
            "context": "customer_support_ticket"
        }
    ],
    "async": False
}

try:
    response = requests.post(
        f"{base_url}/v1/default/banks/{bank_id}/memories",
        headers=headers,
        json=data,
        timeout=120
    )

    if response.ok and response.json().get("success"):
        print("\nCustomer Memory Stored Successfully!")
        print("\nHindsight Response:")
        print(response.json())
    else:
        print("Memory Storage Failed!")
        print("Status Code:", response.status_code)
        print(response.text)

except Exception as e:
    print("Error:", e)
