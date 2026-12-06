"""Tests for get_return_label, generated with the /new-tool skill in M6."""
import pytest

from conftest import call, verify

pytestmark = pytest.mark.m6


def test_label_for_delivered_order_inside_window():
    verify()
    payload, is_error = call("get_return_label", order_id="1042")
    assert not is_error and payload["carrier"] and payload["qr_code_url"].startswith("https://")


def test_outside_window_is_a_business_error():
    verify(order_id="1044")
    payload, is_error = call("get_return_label", order_id="1044")
    assert is_error and payload["errorCategory"] == "business" and payload["isRetryable"] is False


def test_damaged_items_get_sixty_days():
    verify(order_id="1044")
    assert call("get_return_label", order_id="1044", damaged=True)[1] is False


def test_undelivered_order_cannot_be_returned():
    verify("daniel.reyes@example.com", "1050")
    payload, is_error = call("get_return_label", order_id="1051")
    assert is_error and payload["errorCategory"] == "business"
