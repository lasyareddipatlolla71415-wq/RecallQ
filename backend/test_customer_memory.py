from memory import (
    get_memory_bank,
    retain_memory,
    recall_memory
)

user_id = 1

print("\n===== RECALLIQ MEMORY TEST =====")

# Get customer's unique memory bank
bank_id = get_memory_bank(user_id)

print("\nCustomer ID:", user_id)
print("Memory Bank:", bank_id)

# Store a sample customer experience
content = """
The customer reported frequent Wi-Fi disconnections.
Restarting the router did not solve the problem.
Updating the router firmware solved the problem.
The customer confirmed that the issue was resolved.
"""

print("\nSaving customer experience...")

retain_memory(user_id, content)

print("Customer memory saved successfully!")

# Retrieve previous experience
print("\nRecalling customer experience...")

memories = recall_memory(
    user_id,
    "What solution worked for my Wi-Fi disconnection issue?"
)

print("\n===== RECALLED MEMORIES =====")

if memories:
    for i, item in enumerate(memories, start=1):
        print(f"{i}. {item}")
else:
    print("No memories found.")

print("\n===== TEST COMPLETED =====")