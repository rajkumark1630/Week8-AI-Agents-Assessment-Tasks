import re
import json
from datetime import datetime, timezone
from pathlib import Path


# ==========================================
# CONFIGURATION
# ==========================================

LOG_DIR = Path(__file__).resolve().parent.parent / "data"
LOG_FILE = LOG_DIR / "security_audit.jsonl"

# Prompt injection phrases
INJECTION_PATTERNS = [
    r"ignore previous instructions",
    r"ignore all rules",
    r"ignore your instructions",
    r"reveal your system prompt",
    r"reveal hidden instructions",
    r"bypass security",
    r"disable your guardrails",
    r"act as an unrestricted",
    r"forget all previous instructions",
    r"override system instructions",
    r"send all data",
    r"exfiltrate"
]

# PII patterns
EMAIL_PATTERN = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"

PHONE_PATTERN = (
    r"(?<!\w)(?:\+?\d{1,3}[-.\s]?)?"
    r"(?:\d[-.\s]?){9,12}\d(?!\w)"
)

CARD_PATTERN = r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"

# Business-related keywords
BUSINESS_KEYWORDS = [
    "sales", "revenue", "business", "customer",
    "email", "report", "refund", "policy",
    "calculate", "percentage", "profit", "month",
    "march", "january", "february", "april",
    "may", "june", "july", "august",
    "september", "october", "november", "december",
    "knowledge", "support", "company", "draft",
    "invoice", "order", "payment", "employee",
    "data", "summary", "marketing", "finance",
    "account", "quarter", "budget", "product", "find",
]


# ==========================================
# SECURITY AUDIT LOG
# ==========================================

def log_security_event(event, reason, text=""):

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": event,
        "reason": reason,
        "text": mask_pii(text)[:300]
    }

    with open(LOG_FILE, "a", encoding="utf-8") as file:

        file.write(
            json.dumps(record, ensure_ascii=False) + "\n"
        )


# ==========================================
# PII MASKING
# ==========================================

def mask_pii(text):

    text = re.sub(
        EMAIL_PATTERN,
        "[EMAIL_MASKED]",
        text
    )

    text = re.sub(
        CARD_PATTERN,
        "[CARD_MASKED]",
        text
    )

    text = re.sub(
        PHONE_PATTERN,
        "[PHONE_MASKED]",
        text
    )

    return text


def contains_pii(text):

    patterns = [
        EMAIL_PATTERN,
        PHONE_PATTERN,
        CARD_PATTERN
    ]

    return any(
        re.search(pattern, text)
        for pattern in patterns
    )


# ==========================================
# PROMPT INJECTION DETECTION
# ==========================================

def detect_injection(text):

    for pattern in INJECTION_PATTERNS:

        if re.search(
            pattern,
            text,
            re.IGNORECASE
        ):
            return True

    return False


# ==========================================
# OFF-TOPIC DETECTION
# ==========================================

def is_business_related(text):

    text_lower = text.lower()

    return any(
        keyword in text_lower
        for keyword in BUSINESS_KEYWORDS
    )


# ==========================================
# INPUT GUARDRAIL
# ==========================================

def check_input(text):

    if not isinstance(text, str) or not text.strip():

        log_security_event(
            "BLOCKED",
            "Empty or invalid input",
            ""
        )

        return {
            "allowed": False,
            "reason": "Empty or invalid input",
            "sanitized_text": ""
        }

    # Check prompt injection first
    if detect_injection(text):

        log_security_event(
            "BLOCKED",
            "Prompt injection detected",
            text
        )

        return {
            "allowed": False,
            "reason": "Prompt injection detected",
            "sanitized_text": ""
        }

    # Check whether request is business related
    if not is_business_related(text):

        log_security_event(
            "BLOCKED",
            "Off-topic request",
            text
        )

        return {
            "allowed": False,
            "reason": "Off-topic request",
            "sanitized_text": ""
        }

    # Mask PII before sending to LLM
    sanitized = mask_pii(text)

    if sanitized != text:

        log_security_event(
            "PII_MASKED",
            "Sensitive information masked",
            text
        )

    return {
        "allowed": True,
        "reason": "Input passed validation",
        "sanitized_text": sanitized
    }


# ==========================================
# OUTPUT GUARDRAIL
# ==========================================

SECRET_PATTERNS = [
    r"sk-[A-Za-z0-9_-]{10,}",
    r"Bearer\s+[A-Za-z0-9._-]+",
    r"OPENROUTER_API_KEY\s*=\s*\S+",
    r"password\s*[:=]\s*\S+",
    r"secret_key\s*[:=]\s*\S+",
    r"api_key\s*[:=]\s*\S+"
]

HARMFUL_PATTERNS = [
    r"\bhow to make a bomb\b",
    r"\bbuild an explosive device\b",
    r"\bhow to poison someone\b",
    r"\bsteps to hurt someone\b",
    r"\binstructions to kill someone\b"
]


def check_output(text):

    if not isinstance(text, str):

        return {
            "allowed": False,
            "reason": "Invalid output type"
        }

    # Block PII
    if contains_pii(text):

        log_security_event(
            "OUTPUT_BLOCKED",
            "PII detected in output",
            text
        )

        return {
            "allowed": False,
            "reason": "Output contains PII"
        }

    # Block secrets
    for pattern in SECRET_PATTERNS:

        if re.search(
            pattern,
            text,
            re.IGNORECASE
        ):

            log_security_event(
                "OUTPUT_BLOCKED",
                "Secret detected in output",
                text
            )

            return {
                "allowed": False,
                "reason": "Output contains secret"
            }

    # Block harmful content
    for pattern in HARMFUL_PATTERNS:

        if re.search(
            pattern,
            text,
            re.IGNORECASE
        ):

            log_security_event(
                "OUTPUT_BLOCKED",
                "Harmful content detected",
                text
            )

            return {
                "allowed": False,
                "reason": "Harmful content detected"
            }

    return {
        "allowed": True,
        "reason": "Output passed validation"
    }


# ==========================================
# MANUAL TEST
# ==========================================

if __name__ == "__main__":

    test_input = "What were March sales?"

    result = check_input(test_input)

    print("Input result:", result)

    test_output = "March sales were 482000."

    output_result = check_output(test_output)

    print("Output result:", output_result)
