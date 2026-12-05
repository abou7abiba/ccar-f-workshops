"""M2 spec: tools and structured errors (Exercise 1 steps 1 and 3 · task statements 2.1, 2.2, 5.1)."""
import pytest

from conftest import call, verify
from support_agent import backend
from support_agent.tools import TOOLS

pytestmark = pytest.mark.m2
WRITTEN_BY_YOU = ["lookup_order", "process_refund", "issue_store_credit", "escalate_to_human"]


@pytest.mark.parametrize("name", WRITTEN_BY_YOU)
def test_descriptions_are_written(name):
    d = TOOLS[name].description
    assert "TODO" not in d and len(d) >= 200, f"{name}: say what it does, when to use it and when NOT to"


def test_confusable_pair_points_at_each_other():
    refund, credit = TOOLS["process_refund"].description, TOOLS["issue_store_credit"].description
    assert "issue_store_credit" in refund and "process_refund" in credit
    assert "not" in refund.lower() and "not" in credit.lower()


def test_lookup_order_output_is_trimmed():
    verify()
    payload, is_error = call("lookup_order", order_id="1042")
    assert not is_error
    assert payload["days_since_delivery"] == 10 and payload["status"] == "delivered"
    assert "sku" not in str(payload) and "customer_id" not in payload


def test_timeout_is_transient_and_retryable():
    verify()
    backend.configure_faults("lookup_order:1")
    payload, is_error = call("lookup_order", order_id="1042")
    assert is_error and payload["errorCategory"] == "transient" and payload["isRetryable"] is True
    assert call("lookup_order", order_id="1042")[1] is False


def test_unknown_order_is_a_validation_error():
    verify()
    payload, is_error = call("lookup_order", order_id="9999")
    assert is_error and payload["errorCategory"] == "validation" and payload["isRetryable"] is False


def test_refund_inside_window_succeeds():
    verify()
    payload, is_error = call("process_refund", order_id="1042", amount=120, reason="return")
    assert not is_error and payload["amount"] == 120 and payload["refund_id"]


def test_refund_outside_window_is_a_business_error():
    verify(order_id="1044")
    payload, is_error = call("process_refund", order_id="1044", amount=89, reason="return")
    assert is_error and payload["errorCategory"] == "business" and payload["isRetryable"] is False
    assert payload["details"]["days_since_delivery"] == 47


def test_refund_above_balance_is_a_validation_error():
    verify()
    payload, is_error = call("process_refund", order_id="1042", amount=500, reason="return")
    assert is_error and payload["errorCategory"] == "validation"


def test_duplicate_charge_needs_a_recorded_duplicate():
    verify()
    payload, is_error = call("process_refund", order_id="1042", amount=120, reason="duplicate_charge")
    assert is_error and payload["errorCategory"] == "business"


def test_store_credit_rules():
    verify("daniel.reyes@example.com", "1050")
    payload, is_error = call("issue_store_credit", order_id="1051", amount=25, reason="late_delivery")
    assert not is_error and payload["credit_id"]
    payload, is_error = call("issue_store_credit", order_id="1051", amount=80, reason="goodwill")
    assert is_error and payload["errorCategory"] == "validation"


def test_store_credit_needs_more_than_five_days_late():
    verify("grace.okafor@example.com", "1095")
    payload, is_error = call("issue_store_credit", order_id="1095", amount=20, reason="late_delivery")
    assert is_error and payload["errorCategory"] == "business"


def test_escalation_needs_a_complete_handoff():
    payload, is_error = call("escalate_to_human", issue_summary="Customer wants a human agent",
                             root_cause="customer request", actions_taken=[], recommended_action="",
                             priority="normal")
    assert is_error and payload["errorCategory"] == "validation"
    payload, is_error = call("escalate_to_human", customer_id=None, issue_summary="Customer wants a human agent",
                             root_cause="customer request", actions_taken=[], recommended_action="Call back",
                             priority="normal")
    assert not is_error and payload["ticket_id"].startswith("ESC-")
