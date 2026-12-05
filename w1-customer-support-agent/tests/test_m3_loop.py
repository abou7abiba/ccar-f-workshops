"""M3 spec: the agentic loop (Exercise 1 step 2 · task statements 1.1, 2.3). A fake client stands in
for the API, so these tests are free and deterministic."""
import json
from types import SimpleNamespace as NS

import pytest

from conftest import TEST_CFG
from support_agent import loop_raw
from support_agent.agent import build_options

pytestmark = pytest.mark.m3


def tool_use(id_, name, **input_):
    return NS(type="tool_use", id=id_, name=name, input=input_)


def text(t):
    return NS(type="text", text=t)


class FakeClient:
    """Replays scripted responses and records what the loop sent."""
    def __init__(self, *responses):
        self.responses, self.calls = list(responses), []
        self.messages = self

    def create(self, **kwargs):
        self.calls.append({**kwargs, "messages": list(kwargs["messages"])})
        return self.responses.pop(0)


def test_loop_runs_tools_until_end_turn():
    client = FakeClient(
        NS(stop_reason="tool_use", content=[tool_use("t1", "get_customer", email="omar.haddad@example.com", order_id="1042")]),
        NS(stop_reason="end_turn", content=[text("You're verified, Omar.")]),
    )
    result = loop_raw.run_conversation("hi", client=client)
    assert result.reply == "You're verified, Omar."
    assert result.tool_calls == ["get_customer"] and len(client.calls) == 2


def test_tool_results_go_back_in_the_full_history():
    client = FakeClient(
        NS(stop_reason="tool_use", content=[tool_use("t1", "get_customer", email="omar.haddad@example.com", order_id="1042")]),
        NS(stop_reason="end_turn", content=[text("ok")]),
    )
    loop_raw.run_conversation("hi", client=client)
    sent = client.calls[1]["messages"]
    assert [m["role"] for m in sent] == ["user", "assistant", "user"]
    result_block = sent[2]["content"][0]
    assert result_block["type"] == "tool_result" and result_block["tool_use_id"] == "t1"
    assert result_block["is_error"] is False and json.loads(result_block["content"])["verified"] is True


def test_every_tool_use_block_gets_a_result():
    client = FakeClient(
        NS(stop_reason="tool_use", content=[text("Checking both."),
                                            tool_use("a", "get_customer", email="omar.haddad@example.com", order_id="1042"),
                                            tool_use("b", "lookup_order", order_id="1043")]),
        NS(stop_reason="end_turn", content=[text("done")]),
    )
    loop_raw.run_conversation("hi", client=client)
    results = client.calls[1]["messages"][2]["content"]
    assert [r["tool_use_id"] for r in results] == ["a", "b"]


def test_tool_errors_are_returned_not_raised():
    client = FakeClient(
        NS(stop_reason="tool_use", content=[tool_use("t1", "lookup_order", order_id="9999")]),
        NS(stop_reason="end_turn", content=[text("Please check the order number.")]),
    )
    loop_raw.run_conversation("order 9999?", client=client)
    block = client.calls[1]["messages"][2]["content"][0]
    assert block["is_error"] is True and "errorCategory" in json.loads(block["content"])


def test_max_tokens_is_reported():
    client = FakeClient(NS(stop_reason="max_tokens", content=[text("Your refund is")]))
    result = loop_raw.run_conversation("hi", client=client)
    assert result.stop_reason == "max_tokens" and "cut off" in result.reply


def test_sdk_options():
    o = build_options(cfg=TEST_CFG)
    assert "support" in o.mcp_servers and o.allowed_tools == ["mcp__support__*"]
    assert o.tools == [], "remove the built-in tools: a support agent has no use for Bash or Edit"
    assert o.setting_sources == [], "isolate the agent from your own CLAUDE.md and settings"
    assert o.system_prompt and o.max_turns
    assert o.env["ANTHROPIC_BASE_URL"] == "https://api.anthropic.com", "pass the endpoint settings: env=sdk_env(cfg)"


def test_hook_is_registered_on_the_agent():
    hooks = build_options(cfg=TEST_CFG).hooks or {}
    assert "PreToolUse" in hooks and "PostToolUse" in hooks, "pass hooks=HOOKS (you write the hooks in M4)"


def test_blocked_money_action_forces_the_handoff(monkeypatch):
    """2.3 tool_choice: after a policy denial, the NEXT request must call escalate_to_human."""
    monkeypatch.setattr(loop_raw, "check_money_action",
                        lambda name, args, cs: "BLOCKED by policy POL-3: test" if "refund" in name else None)
    client = FakeClient(
        NS(stop_reason="tool_use", content=[tool_use("t1", "process_refund", order_id="1043", amount=650, reason="return")]),
        NS(stop_reason="tool_use", content=[tool_use("t2", "escalate_to_human", issue_summary="Refund above limit",
                                                     root_cause="above the $500 limit", amount_involved=650,
                                                     actions_taken=[], recommended_action="Approve", priority="normal")]),
        NS(stop_reason="end_turn", content=[text("A specialist will follow up.")]),
    )
    result = loop_raw.run_conversation("refund 650", client=client)
    assert "tool_choice" not in client.calls[0], "let the model choose freely at first (auto)"
    assert client.calls[1].get("tool_choice") == {"type": "tool", "name": "escalate_to_human"}
    assert "tool_choice" not in client.calls[2], "back to auto once the handoff is done"
    assert result.tool_calls == ["process_refund", "escalate_to_human"]


def test_pause_turn_continues_and_refusal_stops():
    client = FakeClient(NS(stop_reason="pause_turn", content=[text("Working on it")]),
                        NS(stop_reason="end_turn", content=[text("Done.")]))
    result = loop_raw.run_conversation("hi", client=client)
    assert result.reply == "Done." and len(client.calls) == 2
    assert client.calls[1]["messages"][-1]["role"] == "assistant"      # the paused turn goes back as is
    client = FakeClient(NS(stop_reason="refusal", content=[]))
    result = loop_raw.run_conversation("something harmful", client=client)
    assert result.stop_reason == "refusal" and result.reply and len(client.calls) == 1

