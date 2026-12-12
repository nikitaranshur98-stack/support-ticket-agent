import json
import re
from datetime import date
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "orders.json"
REFUND_WINDOW_DAYS = 30


def load_orders() -> dict:
    with open(DATA_PATH, encoding="utf-8") as f:
        return {order["order_id"]: order for order in json.load(f)}


def get_order(order_id: str | None) -> dict | None:
    if not order_id:
        return None
    return load_orders().get(order_id)


def extract_order_id(message: str) -> str | None:
    match = re.search(
        r"order\s*(?:no\.?|number|id)?\s*#?\s*(\d{3,8})",
        message,
        re.IGNORECASE,
    )
    return match.group(1) if match else None


def find_duplicate_charges(order: dict) -> list[dict]:
    seen = set()
    duplicates = []
    for charge in order["charges"]:
        key = (charge["amount"], charge["date"])
        if key in seen:
            duplicates.append(charge)
        seen.add(key)
    return duplicates


def check_refund_eligibility(order: dict, today: date | None = None) -> dict:
    today = today or date.today()

    if order["status"] == "cancelled":
        return {"eligible": False, "reason": "The order was cancelled."}
    if order["status"] != "delivered":
        return {"eligible": False, "reason": "The order has not been delivered yet."}

    days = (today - date.fromisoformat(order["delivered_on"])).days
    if days > REFUND_WINDOW_DAYS:
        return {
            "eligible": False,
            "reason": f"Delivered {days} days ago, outside the {REFUND_WINDOW_DAYS}-day refund window.",
        }
    return {
        "eligible": True,
        "reason": f"Delivered {days} days ago, within the {REFUND_WINDOW_DAYS}-day refund window.",
    }