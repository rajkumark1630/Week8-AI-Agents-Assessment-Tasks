
import re
from agent.database import log_agent_step


def mask_audit_data(text):

    if text is None:
        return ""

    text = str(text)

    text = re.sub(
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b',
        '[EMAIL_MASKED]',
        text
    )

    text = re.sub(
        r'(?<!\w)(?:\+91[- ]?)?[6-9]\d{9}(?!\w)',
        '[PHONE_MASKED]',
        text
    )

    text = re.sub(
        r'(?<!\d)(?:\d[ -]?){13,19}(?!\d)',
        '[CARD_MASKED]',
        text
    )

    text = re.sub(
        r'sk-or-v1-[A-Za-z0-9_-]+',
        '[SECRET_MASKED]',
        text
    )

    return text


def save_audit(
    run_id,
    step,
    thought,
    action,
    action_input,
    observation,
    tokens,
    status
):

    log_agent_step(
        run_id=run_id,
        step=step,
        thought=mask_audit_data(thought),
        action=mask_audit_data(action),
        action_input=mask_audit_data(action_input),
        observation=mask_audit_data(observation),
        tokens=tokens,
        status=status
    )
