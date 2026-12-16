
import os
from dotenv import load_dotenv
from groq import Groq

# Load API keys
load_dotenv()

# Connect to Groq
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Send a test message
try:
    response = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL"),
        messages=[
            {
                "role": "system",
                "content": "You are RecallIQ, a helpful AI customer support assistant."
            },
            {
                "role": "user",
                "content": "Introduce yourself in two sentences."
            }
        ]
    )

    print("\nGroq API Connected Successfully!")
    print("\nRecallIQ Response:")
    print(response.choices[0].message.content)

except Exception as e:
    print("Connection Failed:", e)
