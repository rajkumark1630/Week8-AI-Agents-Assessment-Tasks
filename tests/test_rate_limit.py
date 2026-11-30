
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from agent.database import initialize_database
from cost_control import check_run_limit, record_usage


def test_max_five_runs_per_hour():

    initialize_database()

    user_id = "rate_test_user"

    # Record 5 runs
    for i in range(5):
        record_usage(
            user_id,
            f"rate-run-{i}",
            100
        )

    # First 5 runs allowed
    assert check_run_limit(user_id) is False

    print("5 runs completed.")
    print("6th run blocked successfully.")


if __name__ == "__main__":
    test_max_five_runs_per_hour()
