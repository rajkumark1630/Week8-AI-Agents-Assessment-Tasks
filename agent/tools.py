
import ast
import operator
import json

from agent.database import get_sales


# ==================================
# TOOL 1: QUERY SALES
# ==================================

def query_sales(month: str):
    """Fetch monthly sales from SQLite database."""

    result = get_sales(month)

    if result is None:
        return {
            "success": False,
            "error": f"No sales data found for {month}"
        }

    return {
        "success": True,
        "month": month,
        "sales": result
    }


# ==================================
# TOOL 2: SEARCH KNOWLEDGE BASE
# ==================================

KNOWLEDGE_BASE = [
    {
        "title": "Company Policy",
        "content": "Customer refunds are processed within 5 business days."
    },
    {
        "title": "Sales Policy",
        "content": "Monthly sales reports are generated at month end."
    },
    {
        "title": "Customer Support",
        "content": "Customer support operates Monday to Friday."
    }
]


def search_kb(query: str):
    """Search mock knowledge base."""

    results = []

    for document in KNOWLEDGE_BASE:
        if query.lower() in (
            document["title"] + " " + document["content"]
        ).lower():
            results.append(document)

    return {
        "success": True,
        "results": results
    }


# ==================================
# TOOL 3: SAFE CALCULATOR
# NO EVAL()
# ==================================

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos
}


def safe_calculate(expression):

    def evaluate(node):

        if isinstance(node, ast.Constant):
            if type(node.value) not in (int, float):
                raise ValueError("Only numbers allowed")

            return node.value

        if isinstance(node, ast.BinOp):
            op_type = type(node.op)

            if op_type not in OPERATORS:
                raise ValueError("Operator not allowed")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if op_type == ast.Pow and abs(right) > 10:
                raise ValueError("Exponent too large")

            result = OPERATORS[op_type](left, right)

            if abs(result) > 1e100:
                raise ValueError("Result too large")

            return result

        if isinstance(node, ast.UnaryOp):
            op_type = type(node.op)

            if op_type not in OPERATORS:
                raise ValueError("Operator not allowed")

            return OPERATORS[op_type](evaluate(node.operand))

        raise ValueError("Invalid mathematical expression")

    try:
        tree = ast.parse(expression, mode="eval")
        result = evaluate(tree.body)

        return {
            "success": True,
            "result": result
        }

    except (ValueError, TypeError, SyntaxError,
            ZeroDivisionError, OverflowError) as error:

        return {
            "success": False,
            "error": str(error)
        }


def calculate(expression: str):
    return safe_calculate(expression)


# ==================================
# TOOL 4: DRAFT EMAIL
# MOCK ONLY - DOES NOT SEND
# ==================================

def draft_email(to: str, subject: str, body: str):

    return {
        "success": True,
        "status": "DRAFTED",
        "to": to,
        "subject": subject,
        "body": body,
        "message": "Email drafted successfully. Not sent."
    }


# ==================================
# TOOL REGISTRY
# ==================================

TOOL_REGISTRY = {

    "query_sales": {
        "function": query_sales,
        "risk": "READ",
        "schema": {
            "type": "object",
            "properties": {
                "month": {"type": "string"}
            },
            "required": ["month"],
            "additionalProperties": False
        }
    },

    "search_kb": {
        "function": search_kb,
        "risk": "READ",
        "schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"}
            },
            "required": ["query"],
            "additionalProperties": False
        }
    },

    "calculate": {
        "function": calculate,
        "risk": "READ",
        "schema": {
            "type": "object",
            "properties": {
                "expression": {"type": "string"}
            },
            "required": ["expression"],
            "additionalProperties": False
        }
    },

    "draft_email": {
        "function": draft_email,
        "risk": "WRITE",
        "schema": {
            "type": "object",
            "properties": {
                "to": {"type": "string"},
                "subject": {"type": "string"},
                "body": {"type": "string"}
            },
            "required": ["to", "subject", "body"],
            "additionalProperties": False
        }
    }
}


# ==================================
# EXECUTE TOOL
# ==================================

def execute_tool(tool_name, arguments):

    if tool_name not in TOOL_REGISTRY:
        return {"success": False, "error": "Unknown tool"}

    try:
        if not isinstance(arguments, dict):
            return {"success": False, "error": "Arguments must be JSON object"}

        schema = TOOL_REGISTRY[tool_name]["schema"]

        required = schema["required"]
        allowed = schema["properties"]

        if set(arguments.keys()) != set(required):
            return {"success": False, "error": "Invalid arguments"}

        for key, value in arguments.items():
            if not isinstance(value, str):
                return {"success": False, "error": f"{key} must be a string"}

        result = TOOL_REGISTRY[tool_name]["function"](**arguments)

        return result

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }
