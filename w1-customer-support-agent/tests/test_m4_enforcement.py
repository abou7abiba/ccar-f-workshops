"""M4 spec: enforcement in code (Exercise 1 step 4 · task statements 1.4, 1.5).
These tests never call the model, so they're deterministic and free."""
import json
from types import SimpleNamespace as NS

import pytest

from conftest import TEST_CFG, call, verify
from support_agent import state
from support_agent.agent import build_options
from support_agent.hooks import check_money_action, pre_tool_use
from support_agent.loop_raw import execute_tool_calls

pytestmark = pytest.mark.m4


def test_refund_blocked_before_verification():
    payload, is_error = call("process_refund", order_id="1042", amount=120, reason="return")
    assert is_error
    assert payload["errorCategory"] == "permission" and payload["isRetryable"] is False
    assert "get_customer" in payload["message"]          # tells the agent what to do next


def test_cannot_touch_another_customers_order():
    verify()                                              # Omar (C001)
    payload, is_error = call("lookup_order", order_id="1050")   # Daniel's order
    assert is_error and payload["errorCategory"] == "permission"
    assert "Daniel" not in json.dumps(payload)            # no leak of the other account


def test_hook_denies_refund_over_cap():
    cs = state.current()
    cs.refunded_total = 120.0
    reason = check_money_action("mcp__support__process_refund", {"amount": 400}, cs)
    assert reason and "escalate_to_human" in reason       # deny AND redirect


def test_hook_allows_up_to_the_cap():
    cs = state.current()
    cs.refunded_total = 120.0
    assert check_money_action("mcp__support__process_refund", {"amount": 380}, cs) is None   # exactly $500
    assert check_money_action("mcp__support__lookup_order", {"order_id": "1042"}, cs) is None


def test_hook_blocks_money_on_fraud_hold():
    cs = state.current()
    cs.fraud_hold = True
    assert check_money_action("mcp__support__issue_store_credit", {"amount": 10}, cs)


async def test_sdk_hook_returns_deny_decision():
    out = await pre_tool_use({"tool_name": "mcp__support__process_refund", "tool_input": {"amount": 650}}, "t1", None)
    assert out["hookSpecificOutput"]["permissionDecision"] == "deny"
    allowed = await pre_tool_use({"tool_name": "mcp__support__process_refund", "tool_input": {"amount": 50}}, "t2", None)
    assert allowed == {}


def test_hook_is_registered_on_the_agent():
    assert "PreToolUse" in (build_options(cfg=TEST_CFG).hooks or {})


def test_raw_loop_applies_the_same_rule():
    verify("omar.haddad@example.com", "1043")
    results = execute_tool_calls([NS(type="tool_use", id="t1", name="process_refund",
                                     input={"order_id": "1043", "amount": 650, "reason": "return"})], [])
    assert results[0]["is_error"] is True and state.current().refunded_total == 0
