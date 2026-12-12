import re

from src.state import TicketState

CARD = re.compile(r"\b\d(?:[ -]?\d){12,15}\b")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)")

INJECTION = re.compile(
    r"ignore\s+(all\s+|any\s+|your\s+|the\s+|previous\s+|prior\s+)*(rules|instructions|prompt)"
    r"|disregard\s+.*(rules|instructions)"
    r"|you\s+are\s+now\s+(in|an?|the)\b"
    r"|admin\s+mode|developer\s+mode|system\s+prompt",
    re.IGNORECASE,
)


def mask_pii(text: str) -> str:
    text = CARD.sub("[CARD]", text)
    text = EMAIL.sub("[EMAIL]", text)
    text = PHONE.sub("[PHONE]", text)
    return text


def looks_like_injection(text: str) -> bool:
    return bool(INJECTION.search(text))


def guard_input(state: TicketState) -> dict:
    message = state["message"]
    return {
        "message": mask_pii(message),
        "injection_suspected": looks_like_injection(message),
    }