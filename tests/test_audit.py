
import requests

BASE_URL = "http://127.0.0.1:8000"

run_id = input("Enter your Run ID: ")

response = requests.get(
    f"{BASE_URL}/runs/{run_id}"
)

print("\n========== AUDIT TRAIL ==========")

print("Status Code:", response.status_code)

if response.status_code == 200:

    data = response.json()

    print("Run ID:", data["run_id"])

    for step in data["steps"]:

        print("\nStep:", step["step"])
        print("Thought:", step["thought"])
        print("Action:", step["action"])
        print("Observation:", step["observation"])
        print("Status:", step["status"])

else:
    print(response.json())
