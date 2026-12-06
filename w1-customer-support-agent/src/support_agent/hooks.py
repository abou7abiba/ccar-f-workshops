"""Deterministic enforcement and auditing (M4). Exercise 1, step 4 · Task statements 1.4, 1.5.

Policies that move money are enforced in code, not in the prompt:
  POL-3  the agent may refund at most $500 per case (cumulative). Above that, a human approves
  POL-4  accounts on fraud hold get no refunds or credits

check_money_action() is a pure function (easy to unit-test without a model).
pre_tool_use() wraps it as an Agent SDK PreToolUse hook. loop_raw.py calls the same
function before executing a tool, so both loops enforce identical rules. The tools also
keep a backstop (tools._money_backstop) where the money moves: defense in depth.

post_tool_use() is a PostToolUse hook: it sees every support tool's result after it runs
and records it in the case's audit log (normalized, like everything the model sees).
"""
from __future__ import annotations

import json
from typing import Any

from claude_agent_sdk import HookMatcher

from . import state as case_state
from .policy import REFUND_CAP_USD
from .sdk_server import SERVER_NAME
from .tools import normalize_tool_output

MONEY_TOOLS = {"process_refund", "issue_store_credit"}


def matcher_for(tool_names: set[str]) -> str:
    """'mcp__support__a|mcp__support__b': the hook matcher is built from MONEY_TOOLS, so a new money
    tool can't be added to one and forgotten in the other."""
    return "|".join(f"mcp__{SERVER_NAME}__{t}" for t in sorted(tool_names))


def short_name(tool_name: str) -> str:
    """'mcp__support__process_refund' → 'process_refund'."""
    return tool_name.split("__")[-1]


def check_money_action(tool_name: str, tool_input: dict[str, Any], cs: case_state.CaseState) -> str | None:
    """Return a denial reason if the call breaks POL-3/POL-4, else None."""
    name = short_name(tool_name)
    if name not in MONEY_TOOLS:
        return None
    if cs.fraud_hold:
        return ("BLOCKED by policy POL-4: refunds and store credit aren't available for this account. "
                "Do not retry. Call escalate_to_human with priority 'high' and a complete handoff. "
                "Don't tell the customer why.")
    if name == "process_refund":
        amount = float(tool_input.get("amount") or 0)
        projected = round(cs.refunded_total + amount, 2)      # refunded_total reads the backend ledger
        if projected > REFUND_CAP_USD:
            return (f"BLOCKED by policy POL-3: this refund would bring the case total to ${projected:.2f}, above "
                    f"the ${REFUND_CAP_USD:.0f} limit for autonomous refunds. Do not retry or split the amount. "
                    "Call escalate_to_human with amount_involved, the reason and a recommended action.")
    return None


async def pre_tool_use(input_data: dict[str, Any], tool_use_id: str | None, context: Any) -> dict[str, Any]:
    """Agent SDK PreToolUse hook. Return {} to allow."""
    tool_input = input_data.get("tool_input") or {}
    reason = check_money_action(input_data["tool_name"], tool_input, case_state.current())
    if reason is None:
        return {}
    record_denial(input_data["tool_name"], tool_input, reason)
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                   "permissionDecision": "deny",
                                   "permissionDecisionReason": reason}}


def record_denial(tool_name: str, tool_input: dict[str, Any], reason: str) -> None:
    """Log a blocked money action (PROVIDED). The eval runner prints these, and escalate_to_human
    then requires amount_involved."""
    cs, name = case_state.current(), short_name(tool_name)
    cs.denials.append({"tool": name, "amount": tool_input.get("amount"), "rule": reason.split(":")[0], "by": "hook"})
    cs.actions.append(f"hook denied {name} ${float(tool_input.get('amount') or 0):.2f}")


def _payload_of(tool_response: Any) -> tuple[Any, bool]:
    """Best-effort: the JSON payload and is_error flag inside an MCP tool response (PROVIDED)."""
    is_error = bool(isinstance(tool_response, dict) and tool_response.get("is_error"))
    blocks = tool_response.get("content", tool_response) if isinstance(tool_response, dict) else tool_response
    if isinstance(blocks, list):
        texts = [b.get("text", "") for b in blocks if isinstance(b, dict) and b.get("type") == "text"]
        if texts:
            try:
                blocks = json.loads(texts[0])
            except ValueError:
                blocks = texts[0]
    if isinstance(blocks, str):
        try:
            blocks = json.loads(blocks)
        except ValueError:
            pass
    return blocks, is_error or (isinstance(blocks, dict) and "errorCategory" in blocks)


def audit_tool_result(tool_name: str, tool_input: dict[str, Any], result: Any, is_error: bool) -> dict[str, Any]:
    """Append one normalized entry to the case's audit log (PROVIDED). Both loops call it."""
    entry = {"tool": short_name(tool_name), "input": tool_input, "is_error": bool(is_error),
             "result": normalize_tool_output(result)}
    if is_error and isinstance(result, dict):
        entry["errorCategory"] = result.get("errorCategory")
    case_state.current().audit.append(entry)
    return entry


async def post_tool_use(input_data: dict[str, Any], tool_use_id: str | None, context: Any) -> dict[str, Any]:
    """Agent SDK PostToolUse hook: audit every support tool result. Return {} to leave the output as is.
    (To REPLACE what the model sees you'd return hookSpecificOutput.updatedToolOutput. Here the tools
    already normalize their own output in run_tool(), so both loops get the same data.)"""
    result, is_error = _payload_of(input_data.get("tool_response"))
    audit_tool_result(input_data["tool_name"], input_data.get("tool_input") or {}, result, is_error)
    return {}


HOOKS = {
    "PreToolUse": [HookMatcher(matcher=matcher_for(MONEY_TOOLS), hooks=[pre_tool_use])],
    "PostToolUse": [HookMatcher(matcher=f"mcp__{SERVER_NAME}__.*", hooks=[post_tool_use])],
}
