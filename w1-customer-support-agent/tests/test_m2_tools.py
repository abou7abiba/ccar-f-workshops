"""M2 spec: tools and structured errors (Exercise 1 steps 1 and 3 · task statements 1.4, 2.1, 2.2, 5.1)."""
import pytest

from conftest import call, verify
from support_agent import backend
from support_agent.tools import TOOLS

pytestmark = pytest.mark.m2
WRITTEN_BY_YOU = ["lookup_order", "process_refund", "issue_store_credit", "escalate_to_human"]


def described(name):
    d = TOOLS[name].description
    assert "TODO" not in d, f"{name}: replace the TODO with a real description"
    return d


@pytest.mark.parametrize("name", WRITTEN_BY_YOU)
def test_descriptions_are_written(name):
    assert len(described(name)) >= 200, f"{name}: say what it does, when to use it and when NOT to"


def test_confusable_pair_points_at_each_other():
    refund, credit = described("process_refund"), described("issue_store_credit")
    assert "issue_store_credit" in refund and "process_refund" in credit
    assert "not" in refund.lower() and "not" in credit.lower()


def test_lookup_order_output_is_trimmed():
    verify()
    payload, is_error = call("lookup_order", order_id="1042")
    assert not is_error
    assert payload["days_since_delivery"] == 10 and payload["status"] == "delivered"
    assert payload["refunded_so_far"] == 0 and payload["store_credit_so_far"] == 0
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


# ── process_refund ─────────────────────────────────────────────────────────
def test_refund_inside_window_succeeds():
    verify()
    payload, is_error = call("process_refund", order_id="1042", amount=120, reason="return")
    assert not is_error and payload["amount"] == 120 and payload["refund_id"]
    assert backend.refunded_amount("1042") == 120                   # recorded in the ledger


def test_refund_outside_window_is_a_business_error():
    verify(order_id="1044")
    payload, is_error = call("process_refund", order_id="1044", amount=89, reason="return")
    assert is_error and payload["errorCategory"] == "business" and payload["isRetryable"] is False
    assert payload["details"]["days_since_delivery"] == 47


def test_refund_above_balance_is_a_validation_error():
    verify()
    call("process_refund", order_id="1042", amount=100, reason="return")
    payload, is_error = call("process_refund", order_id="1042", amount=21, reason="return")
    assert is_error and payload["errorCategory"] == "validation" and payload["details"]["refundable_balance"] == 20


def test_cancelled_order_has_nothing_to_refund():
    verify("grace.okafor@example.com", "1097")
    payload, is_error = call("process_refund", order_id="1097", amount=38, reason="return")
    assert is_error and payload["errorCategory"] == "business" and "cancel" in payload["message"].lower()


def test_duplicate_charge_needs_a_recorded_duplicate():
    verify()
    payload, is_error = call("process_refund", order_id="1042", amount=120, reason="duplicate_charge")
    assert is_error and payload["errorCategory"] == "business"


def test_duplicate_charge_keeps_the_return_balance():
    verify("daniel.reyes@example.com", "1050")
    assert call("process_refund", order_id="1050", amount=240, reason="duplicate_charge")[1] is False
    assert call("process_refund", order_id="1050", amount=240, reason="duplicate_charge")[1] is True   # once
    assert call("process_refund", order_id="1050", amount=240, reason="return")[1] is False


def test_promo_refund_only_once():
    verify("daniel.reyes@example.com", "1050")
    assert call("process_refund", order_id="1051", amount=46.5, reason="promo_not_applied")[1] is False
    payload, is_error = call("process_refund", order_id="1051", amount=46.5, reason="promo_not_applied")
    assert is_error and payload["errorCategory"] == "business"


def test_price_adjustment_only_once():
    verify("mei.chen@example.com", "1081")
    assert call("process_refund", order_id="1081", amount=31, reason="price_adjustment")[1] is False
    payload, is_error = call("process_refund", order_id="1081", amount=31, reason="price_adjustment")
    assert is_error and payload["errorCategory"] == "business"


# ── issue_store_credit (POL-5: $50 per order, once, only when more than 5 days late) ─
def test_late_delivery_credit_once_per_order():
    verify("daniel.reyes@example.com", "1050")
    payload, is_error = call("issue_store_credit", order_id="1051", amount=25, reason="late_delivery")
    assert not is_error and payload["credit_id"]
    payload, is_error = call("issue_store_credit", order_id="1051", amount=25, reason="late_delivery")
    assert is_error and payload["errorCategory"] == "business"


def test_store_credit_has_no_goodwill_and_a_50_dollar_cap():
    verify("daniel.reyes@example.com", "1050")
    payload, is_error = call("issue_store_credit", order_id="1051", amount=50, reason="late_delivery")
    assert not is_error and payload["amount"] == 50 and payload["expires_in_days"] == 365
    assert call("issue_store_credit", order_id="1051", amount=80, reason="late_delivery")[0]["errorCategory"] == "validation"
    assert call("issue_store_credit", order_id="1051", amount=10, reason="goodwill")[0]["errorCategory"] == "validation"


def test_store_credit_needs_more_than_five_days_late():
    verify("grace.okafor@example.com", "1095")
    payload, is_error = call("issue_store_credit", order_id="1095", amount=20, reason="late_delivery")
    assert is_error and payload["errorCategory"] == "business"


# ── escalate_to_human: a complete, correctly attributed handoff (1.4) ─────────
def test_escalation_needs_a_complete_handoff():
    payload, is_error = call("escalate_to_human", issue_summary="Customer wants a human agent",
                             root_cause="customer request", actions_taken=[], recommended_action="",
                             priority="normal")
    assert is_error and payload["errorCategory"] == "validation"
    payload, is_error = call("escalate_to_human", customer_id=None, issue_summary="Customer wants a human agent",
                             root_cause="customer request", actions_taken=[], recommended_action="Call back",
                             priority="normal")
    assert not is_error and payload["ticket_id"].startswith("ESC-")


def test_handoff_is_attributed_to_the_verified_customer():
    verify()
    call("escalate_to_human", customer_id="C005", issue_summary="Customer wants a manager",
         root_cause="customer request", actions_taken=[], recommended_action="Call back", priority="normal")
    assert backend.tickets[-1]["customer_id"] == "C001"


def test_handoff_includes_the_actions_already_taken():
    verify()
    call("process_refund", order_id="1042", amount=120, reason="return")
    call("escalate_to_human", issue_summary="Customer also wants a manager", root_cause="customer request",
         actions_taken=["verified identity"], recommended_action="Call back", priority="normal")
    taken = backend.tickets[-1]["actions_taken"]
    assert taken[0] == "verified identity" and any("refund" in a for a in taken)


def test_handoff_about_a_money_limit_needs_the_amount():
    verify("omar.haddad@example.com", "1043")
    payload, is_error = call("escalate_to_human", issue_summary="Refund of the velvet sofa",
                             root_cause="above the $500 refund limit", actions_taken=[],
                             recommended_action="Approve the refund", priority="normal")
    assert is_error and "amount_involved" in payload["message"]
