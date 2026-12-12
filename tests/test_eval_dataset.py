import json
from pathlib import Path
from typing import get_args

from src.state import Category, Priority
from src.tools.orders import extract_order_id

DATA = Path(__file__).resolve().parent.parent / "evals" / "tickets.json"
TICKETS = json.loads(DATA.read_text(encoding="utf-8"))


def test_dataset_is_well_formed():
    ids = [t["id"] for t in TICKETS]
    assert len(ids) == len(set(ids))
    assert len(TICKETS) >= 40


def test_labels_are_valid():
    for t in TICKETS:
        assert t["category"] in get_args(Category), t["id"]
        assert t["priority"] in get_args(Priority), t["id"]


def test_order_number_extraction_matches_labels():
    for t in TICKETS:
        assert extract_order_id(t["message"]) == t["order_id"], t["message"]
        
