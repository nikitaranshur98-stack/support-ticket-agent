from src.routing import route_by_category, route_after_review


def test_known_categories_route_to_themselves():
    assert route_by_category({"category": "billing"}) == "billing"
    assert route_by_category({"category": "technical"}) == "technical"
    assert route_by_category({"category": "refund"}) == "refund"


def test_other_goes_to_other():
    assert route_by_category({"category": "other"}) == "other"


def test_missing_or_bad_category_goes_to_other():
    assert route_by_category({}) == "other"
    assert route_by_category({"category": "Billing"}) == "other"
    
    
def test_passed_review_is_done():
    assert route_after_review({"review_passed": True, "retry_count": 1}) == "done"


def test_failed_review_retries_when_drafts_left():
    assert route_after_review({"review_passed": False, "retry_count": 1}) == "retry"


def test_failed_review_escalates_after_max_drafts():
    assert route_after_review({"review_passed": False, "retry_count": 3}) == "escalate"


def test_passed_on_last_draft_is_still_done():
    assert route_after_review({"review_passed": True, "retry_count": 3}) == "done"