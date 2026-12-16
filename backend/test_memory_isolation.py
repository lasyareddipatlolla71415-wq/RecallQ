from memory import (
    get_memory_bank,
    retain_memory,
    recall_memory
)

rahul_id = 1
priya_id = 2

print("\n===== RECALLIQ MEMORY ISOLATION TEST =====")

# Get both customer memory banks
rahul_bank = get_memory_bank(rahul_id)
priya_bank = get_memory_bank(priya_id)

print("\nRahul Bank:", rahul_bank)
print("Priya Bank:", priya_bank)

if rahul_bank == priya_bank:
    raise RuntimeError("Memory isolation failed!")

print("\nPASS: Both customers have different memory banks.")

# Save Priya's experience
print("\nSaving Priya's experience...")

retain_memory(
    priya_id,
    """
    The customer reported that her Bluetooth headphones
    were not connecting.
    Removing the headphones from paired devices
    and pairing them again solved the problem.
    The customer confirmed the issue was resolved.
    """
)

print("Priya's memory saved successfully!")

# Ask the same question to both memory banks
query = """
What previous Wi-Fi or Bluetooth problems did
the customer report, and which solutions worked?
"""

rahul_memories = recall_memory(rahul_id, query)
priya_memories = recall_memory(priya_id, query)

print("\n===== RAHUL'S MEMORIES =====")

for item in rahul_memories:
    print("-", item)

print("\n===== PRIYA'S MEMORIES =====")

for item in priya_memories:
    print("-", item)

# Check for cross-customer leakage
rahul_text = " ".join(rahul_memories).lower()
priya_text = " ".join(priya_memories).lower()

rahul_correct = "firmware" in rahul_text
priya_correct = "pairing" in priya_text or "paired" in priya_text

rahul_leak = "bluetooth" in rahul_text
priya_leak = "firmware" in priya_text

print("\n===== FINAL RESULT =====")

if (
    rahul_correct
    and priya_correct
    and not rahul_leak
    and not priya_leak
):
    print("PASS: Customer memory isolation successful!")
    print("No cross-customer memory leakage detected.")
else:
    print("FAIL: Memory isolation needs further checking.")

print("\n===== TEST COMPLETED =====")