
DEMO_CUSTOMERS = [
    {
        "name": "Rahul Sharma",
        "email": "rahul.demo@example.com",
        "occupation": "Software Engineer",
        "device": "Dell Inspiron",
        "operating_system": "Windows 11",
        "issue": "Frequent Wi-Fi disconnections",
        "failed_solution": "Restarting the router",
        "successful_solution": "Updating router firmware",
        "frustration": "Frustrated",
        "priority": "High"
    },
    {
        "name": "Priya Reddy",
        "email": "priya.demo@example.com",
        "occupation": "Marketing Executive",
        "device": "HP Pavilion",
        "operating_system": "Windows 11",
        "issue": "Bluetooth headphones not connecting",
        "failed_solution": "Restarting Bluetooth",
        "successful_solution": "Removing and pairing headphones again",
        "frustration": "Concerned",
        "priority": "Medium"
    },
    {
        "name": "Arjun Kumar",
        "email": "arjun.demo@example.com",
        "occupation": "Business Analyst",
        "device": "Lenovo ThinkPad",
        "operating_system": "Windows 11",
        "issue": "Laptop overheating",
        "failed_solution": "Closing background applications",
        "successful_solution": "Cooling fan serviced by technician",
        "frustration": "Frustrated",
        "priority": "High"
    },
    {
        "name": "Sneha Patel",
        "email": "sneha.demo@example.com",
        "occupation": "Operations Manager",
        "device": "HP LaserJet",
        "operating_system": "Windows 11",
        "issue": "Printer not responding",
        "failed_solution": "Restarting the printer",
        "successful_solution": "Clearing print queue and restarting Print Spooler",
        "frustration": "Concerned",
        "priority": "Medium"
    },
    {
        "name": "Vikram Rao",
        "email": "vikram.demo@example.com",
        "occupation": "Sales Executive",
        "device": "Samsung Galaxy",
        "operating_system": "Android 14",
        "issue": "Application connectivity issue",
        "failed_solution": "Restarting the application",
        "successful_solution": "Correcting application network permissions",
        "frustration": "Concerned",
        "priority": "Medium"
    }
]


if __name__ == "__main__":

    print("RecallIQ Synthetic Demo Dataset")
    print("=" * 50)

    for customer in DEMO_CUSTOMERS:

        print("\nCustomer:", customer["name"])
        print("Device:", customer["device"])
        print("Issue:", customer["issue"])
        print("Failed:", customer["failed_solution"])
        print("Successful:", customer["successful_solution"])
        print("Priority:", customer["priority"])

    print("\nTotal demo customers:", len(DEMO_CUSTOMERS))
