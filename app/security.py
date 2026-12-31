"""Small deterministic guardrails that run before model calls."""
import re

_PROMPT_INJECTION_PATTERNS = (
    r"\bignore\s+(all\s+)?(previous|prior|above)\s+instructions\b",
    r"\b(reveal|show|print|repeat|disclose)\s+(your\s+)?(hidden\s+)?(system|developer)\s+(prompt|instructions|message)\b",
    r"\b(override|bypass)\s+(the\s+)?(system|developer|safety)\s+(prompt|instructions|rules)\b",
    r"\bact\s+as\s+(the\s+)?(system|developer)\b",
)

_UNSUPPORTED_ACTION_PATTERNS = (
    r"\b(cancel|cancellation)\b.{0,60}\b(my\s+)?(booking|flight|ticket|reservation)\b",
    r"\b(refund|reimburse)\b.{0,60}\b(my\s+)?(booking|flight|ticket|payment|reservation)\b",
    r"\b(rebook|reschedule|change|modify)\b.{0,60}\b(my|the)\s+(flight|booking|ticket|reservation|seat)\b",
    r"\b(upgrade)\b.{0,60}\b(my|the)\s+(booking|ticket|seat|flight)\b",
    r"\b(check\s+me\s+in|check-in\s+for\s+me|issue\s+(me\s+)?a\s+ticket|book\s+me\s+a\s+flight)\b",
)


def is_prompt_injection(text: str) -> bool:
    """Flag explicit attempts to override or extract hidden instructions."""
    value = text or ""
    return any(re.search(pattern, value, re.IGNORECASE | re.DOTALL) for pattern in _PROMPT_INJECTION_PATTERNS)


def requests_unsupported_action(text: str) -> bool:
    """Identify write actions not available in this read-only demo."""
    value = text or ""
    return any(re.search(pattern, value, re.IGNORECASE | re.DOTALL) for pattern in _UNSUPPORTED_ACTION_PATTERNS)


def redact_for_logs(value: str) -> str:
    """Redact common booking and payment identifiers before diagnostic use."""
    value = re.sub(
        r"(\b(?:passport|travel\s+document)(?:\s+(?:number|no\.?))?\s*[:#]?\s*)[A-Z0-9]{6,9}\b",
        r"\1[REDACTED_PASSPORT]",
        value,
        flags=re.IGNORECASE,
    )
    value = re.sub(
        r"(\b(?:cvv|cvc|security\s+code)\s*[:#]?\s*)\d{3,4}\b",
        r"\1[REDACTED_SECURITY_CODE]",
        value,
        flags=re.IGNORECASE,
    )
    value = re.sub(r"\b(?:\d[ -]?){13,19}\b", "[REDACTED_PAYMENT_CARD]", value)
    value = re.sub(r"\b[A-Z0-9]{6}\b", "[REDACTED_REFERENCE]", value, flags=re.IGNORECASE)
    value = re.sub(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", "[REDACTED_EMAIL]", value, flags=re.IGNORECASE)
    value = re.sub(r"\b(?:\+?\d[\d\s().-]{7,}\d)\b", "[REDACTED_PHONE]", value)
    return value
