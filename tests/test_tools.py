
from agent.tools import (
    query_sales,
    search_kb,
    calculate,
    draft_email,
    execute_tool
)

def test_sales():
    result = query_sales("March")
    assert result["sales"] == 482000


def test_calculator():
    result = calculate("482000 * 0.12")
    assert result["result"] == 57840


def test_calculator_security():
    result = calculate("__import__('os').system('dir')")
    assert result["success"] is False


def test_knowledge_base():
    result = search_kb("refund")
    assert len(result["results"]) > 0


def test_email():
    result = draft_email(
        "test@example.com",
        "Monthly Report",
        "Sales report attached."
    )
    assert result["status"] == "DRAFTED"


def test_invalid_tool():
    result = execute_tool("unknown", {})
    assert result["success"] is False
