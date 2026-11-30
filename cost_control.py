
from datetime import datetime, timezone, timedelta
from agent.database import get_connection


MAX_TOKENS = 5000
MAX_RUNS_PER_HOUR = 5
MAX_ITERATIONS = 15


def check_token_budget(tokens_used, new_tokens):

    if tokens_used + new_tokens > MAX_TOKENS:
        return False

    return True


def check_run_limit(user_id):

    conn = get_connection()
    cursor = conn.cursor()

    one_hour_ago = (
        datetime.now(timezone.utc) -
        timedelta(hours=1)
    ).isoformat()

    cursor.execute("""
        SELECT COUNT(*) FROM usage
        WHERE user_id = ?
        AND created_at >= ?
    """, (user_id, one_hour_ago))

    count = cursor.fetchone()[0]

    conn.close()

    return count < MAX_RUNS_PER_HOUR


def record_usage(user_id, run_id, tokens):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO usage
        (user_id, run_id, tokens_used, created_at)
        VALUES (?, ?, ?, ?)
    """, (
        user_id,
        run_id,
        tokens,
        datetime.now(timezone.utc).isoformat()
    ))

    conn.commit()
    conn.close()


def check_iteration(step):

    return step <= MAX_ITERATIONS
