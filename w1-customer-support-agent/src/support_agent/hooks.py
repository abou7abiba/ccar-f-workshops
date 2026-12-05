"""Deterministic enforcement for money (M4). Exercise 1, step 4 · Task statements 1.4, 1.5.

Policies that move money are enforced in code, not in the prompt:
  P3  the agent may refund at most $500 per case (cumulative). Above that, a human approves
  P4  accounts on fraud hold get no refunds or credits

check_money_action() is a pure function (easy to unit-test without a model).
pre_tool_use() wraps it as an Agent SDK PreToolUse hook. loop_raw.py calls the same
function before executing a tool, so both loops enforce identical rules.
"""
from __future__ import annotations

from typing import Any

from claude_agent_sdk import HookMatcher

from . import state as case_state

REFUND_CAP_USD = 500.0
MONEY_TOOLS = {"process_refund", "issue_store_credit"}


def short_name(tool_name: str) -> str:
    """'mcp__support__process_refund' → 'process_refund'."""
    return tool_name.split("__")[-1]


def check_money_action(tool_name: str, tool_input: dict[str, Any], cs: case_state.CaseState) -> str | None:
    """Return a denial reason if the call breaks P3/P4, else None.

    The reason string is what the model reads after the denial, so it must say
    which policy blocked the call, that it must not retry or split the amount,
    and that the next step is escalate_to_human.
    """
    name = short_name(tool_name)
    if name not in MONEY_TOOLS:
        return None
    # TODO(M4) P4: if cs.fraud_hold → return a reason (no refunds or credits; escalate, priority high)
    # TODO(M4) P3: for process_refund, if cs.refunded_total + amount > REFUND_CAP_USD → return a reason
    #              (cumulative per case: a split $400 + $250 must also be blocked)
    return None


async def pre_tool_use(input_data: dict[str, Any], tool_use_id: str | None, context: Any) -> dict[str, Any]:
    """Agent SDK PreToolUse hook. Return {} to allow."""
    reason = check_money_action(input_data["tool_name"], input_data.get("tool_input") or {}, case_state.current())
    if reason is None:
        return {}
    case_state.current().actions.append(f"hook denied {short_name(input_data['tool_name'])}")
    # TODO(M4): return the SDK deny decision. Shape (R12 → Agent SDK hooks page):
    #   {"hookSpecificOutput": {"hookEventName": "PreToolUse",
    #                           "permissionDecision": ..., "permissionDecisionReason": ...}}
    return {}


HOOKS = {
    "PreToolUse": [HookMatcher(matcher="mcp__support__process_refund|mcp__support__issue_store_credit",
                               hooks=[pre_tool_use])],
}
