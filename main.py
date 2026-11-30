
import json
import uuid

from pathlib import Path
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from agent.runner import run_agent
from agent.database import get_connection
from cost_control import check_run_limit, record_usage


# =====================================
# APPLICATION
# =====================================

app = FastAPI(
    title="Business Operations Agent",
    description="AI Agent with Guardrails and Human Approval",
    version="1.0"
)

BASE_DIR = Path(__file__).resolve().parent


# =====================================
# REQUEST MODELS
# =====================================

class RunRequest(BaseModel):
    user_id: str
    goal: str


class ToolRequest(BaseModel):
    run_id: str
    tool_name: str
    arguments: dict
    tokens: int = 0


# =====================================
# HOME DASHBOARD
# =====================================

@app.get("/")
def home():

    return FileResponse(
        BASE_DIR / "templates" / "index.html"
    )


# =====================================
# HEALTH CHECK
# =====================================

@app.get("/health")
def health():

    return {
        "status": "healthy",
        "application": "Business Operations Agent"
    }


# =====================================
# START AGENT
# =====================================

@app.post("/agent/run")
def run_business_agent(request: RunRequest):

    if not request.user_id.strip():
        raise HTTPException(
            status_code=400,
            detail="User ID is required"
        )

    if not request.goal.strip():
        raise HTTPException(
            status_code=400,
            detail="Goal is required"
        )

    if not check_run_limit(request.user_id):
        raise HTTPException(
            status_code=429,
            detail="Maximum 5 runs per hour reached"
        )

    run_id = str(uuid.uuid4())

    try:

        result = run_agent(
            request.goal,
            run_id
        )

        record_usage(
            request.user_id,
            run_id,
            result.get("tokens_used", 0)
        )

        return {
            "run_id": run_id,
            "user_id": request.user_id,
            "result": result
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# =====================================
# PENDING ACTIONS
# =====================================

@app.get("/pending-actions")
def get_pending_actions():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM pending_actions
        WHERE status = 'PENDING'
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    result = [
        dict(row)
        for row in rows
    ]

    conn.close()

    return result


# =====================================
# APPROVE ACTION
# =====================================

@app.post("/pending-actions/{action_id}/approve")
def approve_action(action_id: int):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM pending_actions
        WHERE id = ?
    """, (action_id,))

    action = cursor.fetchone()

    if action is None:
        conn.close()

        raise HTTPException(
            status_code=404,
            detail="Pending action not found"
        )

    if action["status"] != "PENDING":
        conn.close()

        raise HTTPException(
            status_code=400,
            detail="Action is not pending"
        )

    cursor.execute("""
        UPDATE pending_actions
        SET status = 'APPROVED'
        WHERE id = ?
    """, (action_id,))

    conn.commit()
    conn.close()

    return {
        "action_id": action_id,
        "status": "APPROVED",
        "message": "Action approved"
    }


# =====================================
# REJECT ACTION
# =====================================

@app.post("/pending-actions/{action_id}/reject")
def reject_action(action_id: int):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM pending_actions
        WHERE id = ?
    """, (action_id,))

    action = cursor.fetchone()

    if action is None:
        conn.close()

        raise HTTPException(
            status_code=404,
            detail="Pending action not found"
        )

    if action["status"] != "PENDING":
        conn.close()

        raise HTTPException(
            status_code=400,
            detail="Action is not pending"
        )

    cursor.execute("""
        UPDATE pending_actions
        SET status = 'REJECTED'
        WHERE id = ?
    """, (action_id,))

    conn.commit()
    conn.close()

    return {
        "action_id": action_id,
        "status": "REJECTED",
        "message": "Action rejected"
    }


# =====================================
# AUDIT TRAIL
# =====================================

@app.get("/runs/{run_id}")
def get_run_audit(run_id: str):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM agent_steps
        WHERE run_id = ?
        ORDER BY step ASC
    """, (run_id,))

    rows = cursor.fetchall()

    result = [
        dict(row)
        for row in rows
    ]

    conn.close()

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Run not found"
        )

    return {
        "run_id": run_id,
        "steps": result
    }


# =====================================
# USAGE MONITORING
# =====================================

@app.get("/usage")
def get_usage():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            user_id,
            COUNT(*) AS total_runs,
            SUM(tokens_used) AS total_tokens
        FROM usage
        GROUP BY user_id
    """)

    rows = cursor.fetchall()

    result = [
        dict(row)
        for row in rows
    ]

    conn.close()

    return {
        "usage": result,
        "max_tokens_per_run": 5000,
        "max_runs_per_hour": 5
    }


# =====================================
# APPLICATION INFO
# =====================================

@app.get("/info")
def application_info():

    return {
        "application": "Business Operations Agent",
        "features": [
            "OpenRouter LLM",
            "Agent Loop",
            "Tool Registry",
            "Input Guardrails",
            "Output Guardrails",
            "Human Approval",
            "Audit Logging",
            "Token Budget",
            "Rate Limiting"
        ],
        "max_iterations": 15,
        "max_tokens": 5000
    }
