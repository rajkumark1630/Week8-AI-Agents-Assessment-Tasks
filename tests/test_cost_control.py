
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from cost_control import (
    check_token_budget,
    check_iteration,
    MAX_TOKENS,
    MAX_ITERATIONS
)


def test_token_budget_allowed():
    assert check_token_budget(1000, 1000) is True


def test_token_budget_exceeded():
    assert check_token_budget(MAX_TOKENS, 1) is False


def test_max_iterations():
    assert check_iteration(15) is True


def test_runaway_loop_stopped():
    assert check_iteration(16) is False


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
