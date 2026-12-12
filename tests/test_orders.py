from datetime import date

from src.tools.orders import (
    extract_order_id,
    get_order,
    find_duplicate_charges,
    check_refund_eligibility,
)

TODAY = date(2026, 11, 26)


def test_extract_order_id_finds_numbers_after_order():
    assert extract_order_id("my order #1042 is broken") == "1042"
    assert extract_order_id("Order number 1043 never came") == "1043"
    assert extract_order_id("ORDER 1047") == "1047"


def test_extract_order_id_ignores_other_numbers():
    assert extract_order_id("no number here") is None
    assert extract_order_id("I paid 1499 rupees") is None


def test_get_order():
    assert get_order("1042")["item"] == "Wireless Earbuds"
    assert get_order("9999") is None
    assert get_order(None) is None


def test_duplicate_charges():
    assert len(find_duplicate_charges(get_order("1042"))) == 1
    assert find_duplicate_charges(get_order("1043")) == []


def test_refund_eligibility():
    assert check_refund_eligibility(get_order("1043"), TODAY)["eligible"] is True
    assert check_refund_eligibility(get_order("1047"), TODAY)["eligible"] is True
    assert check_refund_eligibility(get_order("1044"), TODAY)["eligible"] is False
    assert check_refund_eligibility(get_order("1045"), TODAY)["eligible"] is False
    assert check_refund_eligibility(get_order("1046"), TODAY)["eligible"] is False