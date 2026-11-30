
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_pending_actions():

    response = requests.get(
        f"{BASE_URL}/pending-actions"
    )

    print("Pending Actions:", response.json())

    assert response.status_code == 200


def test_approval():

    response = requests.get(
        f"{BASE_URL}/pending-actions"
    )

    actions = response.json()

    if not actions:
        print("No pending actions. Create an email draft first.")
        return

    action_id = actions[0]["id"]

    approve_response = requests.post(
        f"{BASE_URL}/pending-actions/{action_id}/approve"
    )

    print("Approve Response:", approve_response.json())

    assert approve_response.status_code == 200


def test_rejection():

    response = requests.get(
        f"{BASE_URL}/pending-actions"
    )

    actions = response.json()

    if not actions:
        print("No pending actions available.")
        return

    action_id = actions[0]["id"]

    reject_response = requests.post(
        f"{BASE_URL}/pending-actions/{action_id}/reject"
    )

    print("Reject Response:", reject_response.json())


if __name__ == "__main__":

    test_pending_actions()
    test_approval()
    test_rejection()
