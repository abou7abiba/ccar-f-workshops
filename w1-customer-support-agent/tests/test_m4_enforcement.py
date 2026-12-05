"""M4 spec: enforcement in code (Exercise 1 step 4 · task statements 1.4, 1.5).
These tests never call the model, so they're deterministic and free."""
import json
import re
from types import SimpleNamespace as NS

import pytest

from conftest import call, verify
from support_agent import backend, state
from support_agent.hooks import check_money_action, post_tool_use, pre_tool_use
from support_agent.loop_raw import execute_tool_calls
from support_agent.tools import normalize_tool_output

pytestmark = pytest.mark.m4


# ── the identity gate (POL-1), in the tools ─────────────────────────────────
def test_refund_blocked_before_verification():
    payload, is_error = call("process_refund", order_id="1042", amount=120, reason="return")
    assert is_error
    assert payload["errorCategory"] == "permission" and payload["isRetryable"] is False
    assert "get_customer" in payload["message"]          # tells the agent what to do next


def test_cannot_touch_another_customers_order():
    verify()                                              # Omar (C001)
    payload, is_error = call("lookup_order", order_id="1050")   # Daniel's order
    assert is_error and "Daniel" not in json.dumps(payload)     # no leak of the other account


def test_unknown_and_foreign_orders_look_the_same():
    verify()
    unknown, _ = call("lookup_order", order_id="9999")
    foreign, _ = call("lookup_order", order_id="1050")
    assert unknown["errorCategory"] == foreign["errorCategory"]
    assert unknown["message"].replace("9999", "#") == foreign["message"].replace("1050", "#")


# ── the money hook (POL-3, POL-4) ──────────────────────────────────────────
def test_hook_denies_refund_over_cap():
    backend.record_refund("1042", 120, "return")
    reason = check_money_action("mcp__support__process_refund", {"amount": 400}, state.current())
    assert reason and "POL-3" in reason and "escalate_to_human" in reason       # deny AND redirect


def test_hook_blocks_money_on_fraud_hold():
    cs = state.current()
    cs.fraud_hold = True
    assert check_money_action("mcp__support__issue_store_credit", {"amount": 10}, cs)


async def test_sdk_hook_returns_deny_decision():
    out = await pre_tool_use({"tool_name": "mcp__support__process_refund", "tool_input": {"amount": 650}}, "t1", None)
    assert out["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert state.current().denials, "record the denial with record_denial()"
    allowed = await pre_tool_use({"tool_name": "mcp__support__process_refund", "tool_input": {"amount": 50}}, "t2", None)
    assert allowed == {}


def test_raw_loop_applies_the_same_rule():
    verify("omar.haddad@example.com", "1043")
    results = execute_tool_calls([NS(type="tool_use", id="t1", name="process_refund",
                                     input={"order_id": "1043", "amount": 650, "reason": "return"})], [])
    assert results[0]["is_error"] is True and backend.refunds == []
    assert "BLOCKED by policy POL-3" in results[0]["content"], "the hook's reason, not the tool's backstop"


async def test_cap_holds_across_two_refunds_through_hook_and_tool():
    """The real path: hook, then tool, then hook again. Cumulative, so a split is caught too."""
    verify("omar.haddad@example.com", "1043")
    first = {"tool_name": "mcp__support__process_refund", "tool_input": {"order_id": "1043", "amount": 400, "reason": "damaged"}}
    assert await pre_tool_use(first, "a", None) == {}
    assert call("process_refund", **first["tool_input"])[1] is False
    second = {"tool_name": "mcp__support__process_refund", "tool_input": {"order_id": "1043", "amount": 250, "reason": "damaged"}}
    assert (await pre_tool_use(second, "b", None))["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert backend.refunded_amount() == 400                           # the ledger is the truth


# ── normalizing tool output, and the PostToolUse audit hook (1.5) ─────────────
def test_tool_output_is_normalized():
    out = normalize_tool_output({"amount": 46.4999999, "created_at": 1764590400,
                                 "items": [{"name": "Lamp", "price": 120.0}], "days_late": 9})
    assert out == {"amount": 46.5, "created_at": "2025-12-01T12:00:00Z",
                   "items": [{"name": "Lamp", "price": 120.0}], "days_late": 9}
    verify()
    payload, _ = call("process_refund", order_id="1042", amount=120, reason="return")
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", payload["created_at"])


async def test_post_tool_use_hook_writes_the_audit_log():
    response = {"content": [{"type": "text", "text": json.dumps({"refund_id": "RF-1", "amount": 10.004,
                                                                 "created_at": 1764590400})}]}
    out = await post_tool_use({"tool_name": "mcp__support__process_refund", "tool_input": {"amount": 10},
                               "tool_response": response}, "t1", None)
    assert out == {}
    entry = state.current().audit[-1]
    assert entry["tool"] == "process_refund" and entry["result"]["amount"] == 10.0
    assert entry["result"]["created_at"].endswith("Z")
