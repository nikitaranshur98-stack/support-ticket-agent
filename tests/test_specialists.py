from types import SimpleNamespace

from src.nodes.specialists import billing_specialist, technical_specialist


def test_billing_detects_duplicate_charge():
    state = {"message": "charged twice for order 1042", "order_id": None}
    assert "Duplicate charge detected" in billing_specialist(state)["analysis"]


def test_billing_flags_cancelled_order_that_was_charged():
    state = {"message": "charged for order 1046", "order_id": None}
    assert "PROBLEM" in billing_specialist(state)["analysis"]


def test_billing_asks_for_order_number_when_missing():
    state = {"message": "I was charged twice", "order_id": None}
    assert "order number" in billing_specialist(state)["analysis"]


def _fake_chunk():
    return SimpleNamespace(
        page_content="# Support Hours\nOpen 9 to 6",
        metadata={"source": "support_hours.md"},
    )


def test_technical_uses_chunk_with_high_score(monkeypatch):
    monkeypatch.setattr(
        "src.nodes.specialists.search_with_scores",
        lambda query, k=2: [(_fake_chunk(), 0.99)],
    )
    analysis = technical_specialist({"message": "opening hours?"})["analysis"]
    assert "support_hours.md" in analysis


def test_technical_ignores_chunk_with_low_score(monkeypatch):
    monkeypatch.setattr(
        "src.nodes.specialists.search_with_scores",
        lambda query, k=2: [(_fake_chunk(), 0.0)],
    )
    analysis = technical_specialist({"message": "pizza?"})["analysis"]
    assert "No matching" in analysis