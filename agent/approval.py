import json

from agent.database import (
    get_connection,
    create_pending_action
)


# =====================================
# MOCK TOOLS
# =====================================

def query_sales(month):
    return {
        "month": month,
        "sales": 482000
    }


def draft_email(to, subject, body):
    # Mock only: no real email is sent
    return {
        "message": "Email sent successfully (MOCK)",
        "to": to,
        "subject": subject
    }


def update_crm(customer, status):
    # Mock only: no real CRM is updated
    return {
        "message": "CRM updated successfully (MOCK)",
        "customer": customer,
        "status": status
    }


# =====================================
# TOOL REGISTRY WITH RISK
# =====================================

TOOL_REGISTRY = {
    "query_sales": {
        "risk": "READ",
        "function": query_sales
    },

    "draft_email": {
        "risk": "SEND_DELETE",
        "function": draft_email
    },

    "update_crm": {
        "risk": "SEND_DELETE",
        "function": update_crm
    }
}


# =====================================
# TOOL EXECUTION
# =====================================

def execute_tool(tool_name, arguments, run_id):

    if tool_name not in TOOL_REGISTRY:
        return {
            "status": "ERROR",
            "message": "Unknown tool"
        }

    tool = TOOL_REGISTRY[tool_name]
    risk = tool["risk"]

    if risk == "SEND_DELETE":

        action_id = create_pending_action(
            run_id,
            tool_name,
            arguments
        )

        return {
            "status": "PENDING",
            "action_id": action_id,
            "message": "Human approval required"
        }

    try:
        result = tool["function"](**arguments)

        return {
            "status": "EXECUTED",
            "risk": risk,
            "result": result
        }

    except Exception as error:

        return {
            "status": "ERROR",
            "message": str(error)
        }


# =====================================
# APPROVE ACTION
# =====================================

def approve_action(action_id):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "BEGIN IMMEDIATE"
        )

        cursor.execute("""
            SELECT * FROM pending_actions
            WHERE id = ? AND status = 'PENDING'
        """, (action_id,))

        action = cursor.fetchone()

        if action is None:
            conn.rollback()
            return {
                "status": "ERROR",
                "message": "Action not found or already resolved"
            }

        tool_name = action["tool_name"]

        # Only explicitly approved tools can execute
        if tool_name not in ("draft_email", "update_crm"):
            conn.rollback()
            return {
                "status": "ERROR",
                "message": "Tool not allowed for approval"
            }

        arguments = json.loads(action["action_input"])

        if tool_name == "draft_email":
            result = draft_email(**arguments)

        elif tool_name == "update_crm":
            result = update_crm(**arguments)

        cursor.execute("""
            UPDATE pending_actions
            SET status = 'APPROVED',
                resolved_at = CURRENT_TIMESTAMP,
                result = ?
            WHERE id = ? AND status = 'PENDING'
        """, (
            json.dumps(result),
            action_id
        ))

        conn.commit()

        return {
            "status": "APPROVED",
            "result": result
        }

    except Exception as error:
        conn.rollback()
        return {
            "status": "ERROR",
            "message": str(error)
        }

    finally:
        conn.close()


# =====================================
# REJECT ACTION
# =====================================

def reject_action(action_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE pending_actions
        SET status = 'REJECTED',
            resolved_at = CURRENT_TIMESTAMP,
            result = ?
        WHERE id = ? AND status = 'PENDING'
    """, (
        json.dumps({"message": "Action rejected"}),
        action_id
    ))

    changed = cursor.rowcount

    conn.commit()
    conn.close()

    if changed == 0:
        return {
            "status": "ERROR",
            "message": "Action not found or already resolved"
        }

    return {
        "status": "REJECTED",
        "message": "Action was not executed"
    }
